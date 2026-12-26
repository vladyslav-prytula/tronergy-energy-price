# Examples

Both read the live price and the cheapest hours. They need no key and no package.

```sh
node examples/price.mjs
python3 examples/price.py
```

One run on 26 December 2026 printed:

```text
Now: 1.515000 TRX for 65,000 energy (2026-12-26T19:44:14.476Z)
Cheapest this week: 04:00 to 06:00 UTC, 1.10175 TRX on average
```

An example with an order spends real money, so it isn't here. See [buy-energy.mjs](https://github.com/Tronergy/tronergy-packages/blob/main/packages/js/examples/buy-energy.mjs) in the official packages.
