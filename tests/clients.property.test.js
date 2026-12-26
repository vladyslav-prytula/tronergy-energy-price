// Random prices and orders for the Node.js client. The answers come from this file, so no network is needed.
import assert from 'node:assert/strict'
import { afterEach, test } from 'node:test'
import * as fc from 'fast-check'
import { Tronergy, TronergyError } from '../sdk/tronergy.mjs'

const realFetch = globalThis.fetch
afterEach(() => { globalThis.fetch = realFetch })

function answer(body, status = 200) {
  const asked = []
  globalThis.fetch = async (url, init) => {
    asked.push({ url: new URL(url), ...init })
    return new Response(typeof body === 'string' ? body : JSON.stringify(body), { status })
  }
  return asked
}

const hour = fc.integer({ min: 0, max: 23 })
const point = fc.record({
  time: hour.map((h) => `2026-12-25T${String(h).padStart(2, '0')}:00:00.000Z`),
  priceTrx: fc.oneof(fc.constant(null), fc.integer({ min: 1, max: 50_000_000 }).map((sun) => (sun / 1e6).toFixed(6))),
  basis: fc.constantFrom('quote', 'quote', 'carried', undefined),
})

test('cheapest hours: only real quotes count, and the cheapest is never dearer than another hour', async () => {
  await fc.assert(fc.asyncProperty(fc.array(point, { maxLength: 60 }), async (points) => {
    answer({ points })
    const { hourly, cheapest_hour, dearest_hour, cheapest_window } = await new Tronergy().cheapestHours()
    const real = points.filter(({ priceTrx, basis }) => priceTrx !== null && (basis ?? 'quote') === 'quote')
    assert.equal(hourly.reduce((sum, row) => sum + row.points, 0), real.length)

    if (real.length === 0) return assert.equal(cheapest_hour, null)
    for (const { utc_hour, avg_trx } of hourly) {
      const prices = real.filter(({ time }) => Number(time.slice(11, 13)) === utc_hour).map(({ priceTrx }) => Number(priceTrx))
      assert.ok(avg_trx >= Math.min(...prices) - 1e-6 && avg_trx <= Math.max(...prices) + 1e-6)
      assert.ok(cheapest_hour.avg_trx <= avg_trx && avg_trx <= dearest_hour.avg_trx)
    }
    if (cheapest_window) assert.ok(cheapest_window.avg_trx >= cheapest_hour.avg_trx - 1e-6)
  }))
})

test('price: the amount of energy reaches the API unchanged and without a key', async () => {
  await fc.assert(fc.asyncProperty(fc.integer({ min: 1, max: 6_500_000 }), async (energy) => {
    const asked = answer({ ok: true, priceTrx: '1.443500' })
    await new Tronergy({ apiKey: 'omk_test' }).price(energy)
    assert.equal(asked[0].url.searchParams.get('energy'), String(energy))
    assert.equal(asked[0].headers['x-api-key'], undefined)
  }))
})

test('orders: each one gets its own key, and a given key is kept', async () => {
  const keys = new Set()
  await fc.assert(fc.asyncProperty(fc.integer({ min: 32_000, max: 6_500_000 }), fc.uuid(), async (energy, idempotencyKey) => {
    const asked = answer({ ok: true, operationId: 'op' }, 202)
    const client = new Tronergy('omk_test')
    await client.delegateEnergy('TJRabPrwbZy45sbavfcjinPJC18kjpRTv8', energy)
    await client.delegateEnergy('TJRabPrwbZy45sbavfcjinPJC18kjpRTv8', energy, { idempotencyKey })
    const [first, second] = asked.map(({ body }) => JSON.parse(body))
    assert.equal(first.payload.energy_amount, energy)
    assert.ok(!keys.has(first.idempotencyKey))
    keys.add(first.idempotencyKey)
    assert.equal(second.idempotencyKey, idempotencyKey)
  }))
})

test('a wrong or empty answer becomes a clear error, never a price', async () => {
  await fc.assert(fc.asyncProperty(fc.oneof(fc.string(), fc.constant('{}'), fc.constant('<html>')), fc.integer({ min: 400, max: 428 }), async (body, status) => {
    answer(body, status)
    await assert.rejects(new Tronergy({ maxRetries: 0 }).price(), (error) => error instanceof TronergyError && error.status === status)
  }))
})

test('a lost connection is reported after the last try', async () => {
  globalThis.fetch = async () => { throw new TypeError('fetch failed') }
  await assert.rejects(new Tronergy({ maxRetries: 0 }).price(), { code: 'NETWORK_ERROR' })
})
