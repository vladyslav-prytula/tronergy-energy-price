#!/usr/bin/env python3
"""Refresh the figures in README.md.

Only the text between two pairs of marks is rewritten.
STATIC:ANSWER: the energy comes from a simulated USDT transfer on a public node, the burn from the network price,
the rent from the live quote. If one of them is missing or looks wrong, the README stays as it is.
STATIC:PRICE: computed from hourly quotes (basis=quote). Repeated points are left out.

Run: python3 tools/update_readme_static.py
"""
import json, os, re, statistics, sys
from datetime import datetime, timezone

from open_https import open_https

HIST = "https://apiv2.tronergy.io/api/relayer_tron/public/price-history?hours=168&energy=65000"
RATE = "https://apiv2.tronergy.io/api/relayer_tron/public/rate?energy="
NODE = "https://tron-rpc.publicnode.com/wallet/"
USDT = "TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t"
SENDER = "TNXoiAJ3dct8Fjg4M9fkLFh9S2v9TXc32G"  # a public address that holds USDT
HOLDER = "891cdb91d149f23b1a45d9c5ca78a88d0cb44c18"  # TNUC9Qb1rRpS5CbWLmNMxXBjyFoydXjWFR
NO_HOLDER = "3695eacdc2dd05036c8a45710c64a24f0dda332a"  # TEwq5r7nU7eDzeTLPUkPsgdPEhv5fGdW44
TRANSFER_BYTES = 345
HERE = os.path.dirname(os.path.abspath(__file__))
WORKSPACE_SITE = os.path.join(HERE, "..", "content", "site")
SITE = WORKSPACE_SITE if os.path.isdir(WORKSPACE_SITE) else os.path.dirname(HERE)
README = os.path.join(SITE, "README.md")
BLOCK = re.compile(r"(<!--STATIC:PRICE-->\n).*?(<!--/STATIC:PRICE-->)", re.S)
ANSWER = re.compile(r"(<!--STATIC:ANSWER-->\n).*?(<!--/STATIC:ANSWER-->)", re.S)


def fetch():
    with open_https(HIST, headers={"User-Agent": "tronergy-readme/1.0", "Accept": "application/json"}) as response:
        return json.load(response)["points"]


def ask(url, body=None):
    data = None if body is None else json.dumps(body).encode()
    headers = {"User-Agent": "tronergy-readme/1.0", "Accept": "application/json", "Content-Type": "application/json"}
    with open_https(url, data=data, headers=headers) as response:
        return json.load(response)


def simulated_energy(recipient):
    reply = ask(NODE + "triggerconstantcontract", {
        "owner_address": SENDER, "contract_address": USDT, "function_selector": "transfer(address,uint256)",
        "parameter": recipient.rjust(64, "0") + f"{1_000_000:064x}", "visible": True,
    })
    if reply["result"].get("message") or reply["transaction"]["ret"][0].get("ret") == "FAILED":
        sys.exit("the simulated transfer failed, README left unchanged")
    return reply["energy_used"]


def fetch_answer():
    chain = {item["key"]: item.get("value", 0) for item in ask(NODE + "getchainparameters")["chainParameter"]}
    return {
        "energy": [simulated_energy(HOLDER), simulated_energy(NO_HOLDER)],
        "energy_sun": chain["getEnergyFee"], "bandwidth_sun": chain["getTransactionFee"],
        "rates": [ask(RATE + "65000"), ask(RATE + "131000")],
    }


def render_answer(found):
    (holder, none), rates = found["energy"], found["rates"]
    if not 0 < holder <= 65_000 < none <= 131_000:
        sys.exit(f"unexpected energy {holder} and {none}, README left unchanged")
    if not all(rate.get("ok") for rate in rates):
        sys.exit("no live price, README left unchanged")
    burned = [energy * found["energy_sun"] / 1e6 for energy in (holder, none)]
    rented = [float(rate["priceTrx"]) for rate in rates]
    quoted = datetime.fromisoformat(rates[0]["quotedAt"].replace("Z", "+00:00")).astimezone(timezone.utc)
    when = f"{quoted.day} {quoted:%B %Y}, {quoted:%H:%M} UTC"
    bandwidth = found["bandwidth_sun"] * TRANSFER_BYTES / 1e6
    return (
        f"**{burned[0]:.2f} TRX if the recipient holds USDT, {burned[1]:.2f} TRX if it holds none.** The network burns this "
        f"when the sending wallet has no energy. With energy rented from Tronergy it was {rented[0]:.2f} or {rented[1]:.2f} TRX "
        f"on {when}. Bandwidth adds up to {bandwidth:g} TRX in every case.\n\n"
        "| The recipient | Energy needed | Burned without energy | Energy to rent | Rented for 1 hour |\n"
        "| --- | --- | --- | --- | --- |\n"
        f"| holds USDT | {holder:,} | {burned[0]:.4f} TRX | 65,000 | {rented[0]:.2f} TRX |\n"
        f"| holds no USDT, for example a new address | {none:,} | {burned[1]:.4f} TRX | 131,000 | {rented[1]:.2f} TRX |\n\n"
        f"Checked on {when}: the energy with a simulated transfer on a public TRON node, the burn with the network price of "
        f"{found['energy_sun']} sun per energy.\n"
    )


def period(start, end):
    first, last = (datetime.strptime(iso[:10], "%Y-%m-%d") for iso in (start, end))
    begin = f"{first.day}"
    if first.month != last.month:
        begin += f" {first:%B}"
    if first.year != last.year:
        begin += f" {first.year}"
    return f"From {begin} to {last.day} {last:%B %Y}"


def render(points):
    quotes = [p for p in points if (p.get("basis") or "quote") == "quote" and p.get("priceTrx") is not None]
    if len(quotes) < 120:
        sys.exit(f"only {len(quotes)} quotes, README left unchanged")
    by_hour = {}
    for point in quotes:
        by_hour.setdefault(int(point["time"][11:13]), []).append(point["priceTrx"])
    if len(by_hour) < 24:
        sys.exit("some hours have no quote, README left unchanged")
    pair = {h: statistics.median(by_hour[h] + by_hour[(h + 1) % 24]) for h in range(24)}
    mean_pair = {h: statistics.mean(by_hour[h] + by_hour[(h + 1) % 24]) for h in range(24)}
    low = min(range(24), key=lambda h: (pair[h], mean_pair[h]))
    single = {h: statistics.median(v) for h, v in by_hour.items()}
    high = max(range(24), key=lambda h: (single[h], statistics.mean(by_hour[h])))
    return (
        f"At Tronergy, {low:02d}:00 to {(low + 2) % 24:02d}:00 UTC. {period(quotes[0]['time'], quotes[-1]['time'])}, "
        f"the median price of 65,000 energy was {pair[low]:.2f} TRX in those hours and {single[high]:.2f} TRX "
        f"at {high:02d}:00 UTC. This is one week from one seller, based on {len(quotes)} hourly quotes, "
        "so check the live price before you buy.\n"
    )


def main():
    text = open(README, encoding="utf-8").read()
    if not BLOCK.search(text) or not ANSWER.search(text):
        sys.exit("README.md has no STATIC:PRICE or no STATIC:ANSWER block")
    block, answer = render(fetch()), render_answer(fetch_answer())
    new = BLOCK.sub(lambda m: m.group(1) + block + m.group(2), text, count=1)
    new = ANSWER.sub(lambda m: m.group(1) + answer + m.group(2), new, count=1)
    if new != text:
        open(README, "w", encoding="utf-8").write(new)
    print(("updated: " if new != text else "unchanged: ") + answer.strip() + "\n" + block.strip())


if __name__ == "__main__":
    main()
