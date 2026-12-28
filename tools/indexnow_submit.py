#!/usr/bin/env python3
"""Submit the microsite URLs to IndexNow (Bing/Yandex/Seznam/Naver) after a push.

Key file lives in the site repo root: <key>.txt  and must be live at
https://vladyslav-prytula.github.io/tronergy-energy-price/<key>.txt before submitting.

Usage: python3 tools/indexnow_submit.py [key]
"""
import json, sys

from open_https import open_https

BASE = "https://vladyslav-prytula.github.io/tronergy-energy-price/"
HOST = "vladyslav-prytula.github.io"
PATHS = ["", "cheapest-time.html", "widget.html", "usdt-trc20-fees-at-volume.html",
         "gasless-trc20-api.html", "price-api.html", "python-sdk.html", "node-sdk.html",
         "mcp-server.html", "data.html", "llms.txt", "uptime.html",
         "who-pays-usdt-fees.html", "tron-fee-statistics.html",
         "other-places.html", "feed.xml"]

def main():
    key = sys.argv[1] if len(sys.argv) > 1 else "5243851490243b5d49a58affeb4ebdab"
    key_location = f"{BASE}{key}.txt"
    # fail loudly if the key file is not live — IndexNow rejects the whole batch otherwise
    with open_https(key_location, timeout=20) as r:
        live = r.read().decode().strip()
    if live != key:
        raise SystemExit(f"key file mismatch at {key_location}: {live!r}")
    body = json.dumps({"host": HOST, "key": key, "keyLocation": key_location,
                       "urlList": [BASE + p for p in PATHS]}).encode()
    with open_https("https://api.indexnow.org/indexnow", data=body, method="POST",
                    headers={"Content-Type": "application/json; charset=utf-8"}) as r:
        print("IndexNow:", r.status, r.reason, f"({len(PATHS)} urls)")

if __name__ == "__main__":
    main()
