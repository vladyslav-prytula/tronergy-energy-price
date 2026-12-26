# Price data, field by field

The [price API page](https://vladyslav-prytula.github.io/tronergy-energy-price/price-api.html) has examples in more languages. Neither address needs a key.

## The price now

`GET https://apiv2.tronergy.io/api/relayer_tron/public/rate?energy=65000`

```json
{"ok":true,"currency":"TRX","energy":65000,"billedEnergy":65000,"priceTrx":"1.515000","priceSun":"1515000","sunPerEnergy":23.3077,"quotedAt":"2026-12-26T19:43:11.833Z"}
```

| Field | Type | Meaning |
| --- | --- | --- |
| `ok` | boolean | `true` when there is a price |
| `currency` | string | Always `TRX` |
| `energy` | number | The amount you asked for, rounded up to the next thousand. From 32,000 to 6,500,000 |
| `billedEnergy` | number | The amount you would pay for |
| `priceTrx` | string | The whole price in TRX. It is a text, so that no digit gets lost |
| `priceSun` | string | The same price in sun. 1 TRX is 1,000,000 sun |
| `sunPerEnergy` | number | The price of one unit of energy in sun. The network itself burns 100 |
| `quotedAt` | string | When this price was made, in UTC. Prices change, so ask again before you buy |

An amount outside these limits gets `{"ok":false,"error":"Invalid query parameters"}`.

## The price in the past

`GET https://apiv2.tronergy.io/api/relayer_tron/public/price-history?hours=168&energy=65000`

`hours` goes from 1 to 168, which is one week. The answer holds `window` (from and to), `latest` and `points`, one point for each hour:

| Field of a point | Type | Meaning |
| --- | --- | --- |
| `time` | string | Start of the hour in UTC |
| `priceTrx` | number or null | Price for the amount you asked for |
| `sunPerEnergy` | number or null | The same price for one unit of energy |
| `basis` | string or null | `quote`: a price made in that hour. `carried`: no new price in that hour, so the one before is repeated |

Leave out the `carried` points when you count an average. They would count the same price twice.

## The files in this repository

| File | Content |
| --- | --- |
| [`data/price.json`](../data/price.json) | The last price for 65,000 and 131,000 energy. The price card shows it, marked "not live", when the API doesn't answer |
| [`data/tron-energy-price-hourly.csv`](../data/tron-energy-price-hourly.csv) and [`.json`](../data/tron-energy-price-hourly.json) | Average, lowest and highest price for each hour of the day over 7 days |
| [`data/tron-energy-price-points.csv`](../data/tron-energy-price-points.csv) | Every hour behind these averages, with its `basis` |
| [`data/tron-fee-statistics.csv`](../data/tron-fee-statistics.csv) | Fee numbers by month |
| [`data/uptime-log.json`](../data/uptime-log.json) | Every check of the price API |
| [`data/fee-study/`](../data/fee-study/README.md) | One week of USDT transfers: who paid the fee, and how |

## More

- [Examples](../examples/README.md) in JavaScript and Python
- [One-file clients](../sdk/README.md) and how to move to the official packages
- [MCP server](../mcp/README.md) for AI assistants
- [Tests](../tests/README.md)
