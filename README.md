# What does a USDT transfer on TRON cost now?

<!--STATIC:ANSWER-->
**6.43 TRX if the recipient holds USDT, 13.03 TRX if it holds none.** The network burns this when the sending wallet has no energy. With energy rented from Tronergy it was 1.39 or 2.77 TRX on 26 December 2026, 21:56 UTC. Bandwidth adds up to 0.345 TRX in every case.

| The recipient | Energy needed | Burned without energy | Energy to rent | Rented for 1 hour |
| --- | --- | --- | --- | --- |
| holds USDT | 64,285 | 6.4285 TRX | 65,000 | 1.39 TRX |
| holds no USDT, for example a new address | 130,285 | 13.0285 TRX | 131,000 | 2.77 TRX |

Checked on 26 December 2026, 21:56 UTC: the energy with a simulated transfer on a public TRON node, the burn with the network price of 100 sun per energy.
<!--/STATIC:ANSWER-->

Why there are two prices, and how to pay less: [USDT TRC20 transfer fee](https://tronergy.io/usdt-trc20-fee). To rent the energy for one transfer, open [the order page](https://docs.tronergy.io/order) or see [below](#order-tron-energy-without-an-account-also-in-an-ai-chat). We are Tronergy, we sell this energy, and the rental prices here are ours.

The table above is a snapshot with its time. The [price page](https://vladyslav-prytula.github.io/tronergy-energy-price/) and the price API below give the price of this moment, without a key.

- **[Read the live price](https://vladyslav-prytula.github.io/tronergy-energy-price/)**
- **[Install an official package](https://github.com/Tronergy/tronergy-packages#install)** for TypeScript, Python, PHP or n8n
- **[Send USDT without TRX](https://docs.tronergy.io/docs/guides/send-usdt)**

## Check it yourself

This asks a public TRON node to simulate a transfer of 1 USDT to an address that holds none. Nothing is signed or sent.

```sh
curl -s https://tron-rpc.publicnode.com/wallet/triggerconstantcontract -d '{
  "owner_address": "TNXoiAJ3dct8Fjg4M9fkLFh9S2v9TXc32G",
  "contract_address": "TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t",
  "function_selector": "transfer(address,uint256)",
  "parameter": "0000000000000000000000003695eacdc2dd05036c8a45710c64a24f0dda332a00000000000000000000000000000000000000000000000000000000000f4240",
  "visible": true
}' | grep -o '"energy_used":[^,]*'
```

The answer is the energy, 130285 in December 2026. Multiply it by `getEnergyFee` from `wallet/getchainparameters`, which is 100 sun, and divide by 1,000,000 to get TRX. For your own recipient, run `npx tron-usdt-fee RECIPIENT`.

## Order TRON energy without an account, also in an AI chat

1. Open `https://dash.tronergy.io/buy#from=SENDER&to=RECEIVER`. `SENDER` is your own wallet that sends the USDT and gets the energy. `RECEIVER` is the address that receives the USDT.
2. Compare both addresses with your own. The shop checks the receiver, chooses 65,000 or 131,000 energy and shows the price.
3. Create the payment. Pay the exact amount once, in TRX, from your own wallet and not from an exchange.
4. Wait until the page says that the energy is there. Only then send the USDT, within one hour. Keep 0.345 TRX for bandwidth.

An AI assistant can do the first steps for you. Give it [docs.tronergy.io/order](https://docs.tronergy.io/order) and both addresses, and it answers with the size, the price and this link. If it is connected to our MCP server `https://docs.tronergy.io/mcp`, its tool `create_energy_order` creates the unpaid order inside the chat. You still pay from your own wallet.

Never give a private key or a seed phrase to anyone for this. We do not ask for one. More: [rent TRON energy](https://tronergy.io/rent-tron-energy), [order with an AI assistant](https://tronergy.io/order-energy-with-ai).

## Installation

You can ask the price API directly, without installing anything:

```sh
curl "https://apiv2.tronergy.io/api/relayer_tron/public/rate?energy=65000"
```

```json
{"ok":true,"currency":"TRX","energy":65000,"billedEnergy":65000,"priceTrx":"1.385000","priceSun":"1385000","sunPerEnergy":21.3077,"quotedAt":"2026-12-26T21:53:34.211Z"}
```

This is a real answer from 26 December 2026, 21:53 UTC. It shows the form of the answer; the price has changed since then. That much energy is enough for one USDT transfer to someone who already holds USDT. Bandwidth is extra.

For your own code, take the official package:

```sh
npm install tronergy
```

There are packages for [Python, PHP and n8n](https://github.com/Tronergy/tronergy-packages#install) too.

## Usage

Save this as `price.mjs` and run `node price.mjs`:

```js
import { Tronergy } from 'tronergy'

const tronergy = new Tronergy()
const { priceTrx } = await tronergy.prices.current(65_000)
console.log(`65,000 energy for 1 hour costs ${priceTrx} TRX`)
```

[examples/](examples/README.md) does the same without any package, in JavaScript and Python. [docs/](docs/README.md) explains every field of the answer.

This repository contains the average, minimum and maximum price for each UTC hour over the last 7 days, as CSV and JSON: [`data/tron-energy-price-hourly.csv`](data/tron-energy-price-hourly.csv) and [`data/tron-energy-price-hourly.json`](data/tron-energy-price-hourly.json). Every hour behind those averages is in [`data/tron-energy-price-points.csv`](data/tron-energy-price-points.csv), marked as quoted in that hour or not. The data is published by Tronergy, which sells TRON energy, and shows Tronergy's own prices.

## What time of day is TRON energy cheapest?

<!--STATIC:PRICE-->
At Tronergy, 04:00 to 06:00 UTC. From 19 to 26 December 2026, the median price of 65,000 energy was 1.11 TRX in those hours and 2.10 TRX at 17:00 UTC. This is one week from one seller, based on 153 hourly quotes, so check the live price before you buy.
<!--/STATIC:PRICE-->

## How much energy does a USDT TRC-20 transfer need?

64,285 energy if the recipient already holds USDT, and 130,285 if the recipient holds none, because the address is new or sent all its USDT away. The amount of USDT does not matter. Energy is sold in rounded sizes, 65,000 and 131,000, which leave a little spare.

## Who pays the USDT fee on TRON?

Most transfers burn no TRX for energy. In one week of December 2026, 91.1% of successful direct USDT transfers used staked, delegated or rented energy, and 7.8% burned TRX for all of it. See [the study, its limits and the data](https://vladyslav-prytula.github.io/tronergy-energy-price/who-pays-usdt-fees.html).

## Why did my USDT transfer fail with OUT_OF_ENERGY?

The transaction reached its energy limit before it finished. The USDT stays in the sending wallet, but TRX already burned is not returned. The fee limit caps all energy the call uses, including staked or rented energy, so check both the available energy and the fee limit before you try again.

## Is there a price API without a key?

Yes:

```sh
curl "https://apiv2.tronergy.io/api/relayer_tron/public/rate?energy=65000"
curl "https://apiv2.tronergy.io/api/relayer_tron/public/price-history?hours=168&energy=65000"
```

Prices change during the day. Every answer to the first request includes the time of the quote. The fields are described in the [price API reference](https://vladyslav-prytula.github.io/tronergy-energy-price/price-api.html).

## Tronergy MCP server

Let Claude, ChatGPT, Cursor or VS Code answer with the live price, and use your Tronergy account if you sign in. There are two servers, with different tools.

### Hosted server: nothing to install

| Address | What the assistant can do |
| --- | --- |
| `https://docs.tronergy.io/mcp/account` | You sign in in the browser and press Allow. It can then also read your balance and orders. If you allow spending, it can rent energy and relay USDT transfers that you signed, up to your limit for 24 hours |
| `https://docs.tronergy.io/mcp` | No account: read live prices and the price history, and prepare an energy order that you pay from your own wallet |

Servers and scripts send a [Tronergy API key](https://docs.tronergy.io/docs/authentication) in the header `x-api-key` to `https://docs.tronergy.io/mcp`.

No tool accepts a private key. Transactions come back unsigned, and you sign them yourself. Two tools spend your prepaid TRX balance, `rent_energy` and `submit_signed_transaction`. Both need a maximum price and order nothing if the price is above it at the last check.

#### Claude Code

```sh
claude mcp add --transport http tronergy https://docs.tronergy.io/mcp/account
claude mcp login tronergy
```

#### VS Code

[review and install the server](https://vscode.dev/redirect?url=vscode%3Amcp%2Finstall%3F%257B%2522name%2522%253A%2522tronergy%2522%252C%2522type%2522%253A%2522http%2522%252C%2522url%2522%253A%2522https%253A%252F%252Fdocs.tronergy.io%252Fmcp%252Faccount%2522%257D). Check the address before you approve it.

#### Cursor

Add this to `~/.cursor/mcp.json`.

```json
{
  "mcpServers": {
    "tronergy": { "url": "https://docs.tronergy.io/mcp/account" }
  }
}
```

Then ask: *What does it cost to send USDT on TRON now if the recipient already holds USDT, and if it holds none?* The answer gives the time of the quote. You can compare it with the [public price feed](https://apiv2.tronergy.io/api/relayer_tron/public/price-feed).

Claude on the web, ChatGPT, all tools and the limits: [setup guide](https://docs.tronergy.io/docs/guides/mcp).

### Local server: price history and cheapest hours

Download the `.mcpb` file from [Releases](https://github.com/vladyslav-prytula/tronergy-energy-price/releases) and open it in Claude Desktop. This server runs on your computer, only reads prices, takes no key and has four tools:

- `get_energy_price`: current price for an amount of energy
- `get_price_history`: lowest, highest and average price over up to 168 hours
- `get_cheapest_hours`: average price by UTC hour
- `estimate_transfer_cost`: cost of a number of USDT transfers

To run it in another client, see [mcp/README.md](mcp/README.md).

## Pages

[![The live price page, opened on 26 December 2026](docs/price-page.png)](https://vladyslav-prytula.github.io/tronergy-energy-price/)

| Page | What it shows |
| --- | --- |
| [Price today](https://vladyslav-prytula.github.io/tronergy-energy-price/) | Live cost of 65,000 and 131,000 energy, compared with burning TRX |
| [Cheapest hours](https://vladyslav-prytula.github.io/tronergy-energy-price/cheapest-time.html) | Average price for each UTC hour |
| [Who pays the USDT fee](https://vladyslav-prytula.github.io/tronergy-energy-price/who-pays-usdt-fees.html) | One week of TRON blocks, with method and CSV files |
| [TRON fee statistics](https://vladyslav-prytula.github.io/tronergy-energy-price/tron-fee-statistics.html) | Monthly fee numbers with a CSV file |
| [Fees at volume](https://vladyslav-prytula.github.io/tronergy-energy-price/usdt-trc20-fees-at-volume.html) | Monthly cost for 1,000 to 100,000 transfers |
| [Send USDT without TRX](https://vladyslav-prytula.github.io/tronergy-energy-price/gasless-trc20-api.html) | Sending USDT from a wallet with no TRX |
| [Price data](https://vladyslav-prytula.github.io/tronergy-energy-price/data.html) | The hourly dataset and how it is made |
| [Price widget](https://vladyslav-prytula.github.io/tronergy-energy-price/widget.html) | A live price card for your site |
| [Fee calculator for your site](https://tronergy.io/tools/usdt-fee-widget) | A USDT transfer calculator to embed, in 8 languages, without cookies |
| [Python SDK](https://vladyslav-prytula.github.io/tronergy-energy-price/python-sdk.html), [Node.js SDK](https://vladyslav-prytula.github.io/tronergy-energy-price/node-sdk.html) | The older one-file clients, replaced by the [official packages](https://github.com/Tronergy/tronergy-packages) |
| [MCP server](https://vladyslav-prytula.github.io/tronergy-energy-price/mcp-server.html) | Setup and example answers |
| [Uptime record](https://vladyslav-prytula.github.io/tronergy-energy-price/uptime.html) | Checks of the price API and the hours without a quote |

## Contributing

[![Check](https://github.com/vladyslav-prytula/tronergy-energy-price/actions/workflows/check.yml/badge.svg)](https://github.com/vladyslav-prytula/tronergy-energy-price/actions/workflows/check.yml) [![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

Bug reports, examples and fixes are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md), or [open an issue](https://github.com/vladyslav-prytula/tronergy-energy-price/issues) for a wrong price, an SDK bug or a missing example.

## License

Code: [MIT](LICENSE). Everything in the `data` folder: [CC BY 4.0](data/LICENSE), credit Tronergy with a link to [tronergy.io](https://tronergy.io).

Made by [Tronergy](https://tronergy.io), a TRON energy rental service. Docs: [docs.tronergy.io](https://docs.tronergy.io)

Built and maintained by [Vladyslav Prytula](https://vladyslav-prytula.github.io/). Available from January 2027: [book a 15-minute call](https://cal.com/vladyslav-sfnxbc/15min).
