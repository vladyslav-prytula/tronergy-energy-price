// What does a USDT transfer on TRON cost now, and when was it cheapest this week?
// Run: node examples/price.mjs
import { Tronergy } from '../sdk/tronergy.mjs'

const tronergy = new Tronergy()
const price = await tronergy.price(65_000)
const { cheapest_window: window } = await tronergy.cheapestHours()

console.log(`Now: ${price.priceTrx} TRX for 65,000 energy (${price.quotedAt})`)
if (window) console.log(`Cheapest this week: ${window.from_utc} to ${window.to_utc} UTC, ${window.avg_trx} TRX on average`)
