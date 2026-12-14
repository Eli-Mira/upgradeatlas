import test from 'node:test'
import assert from 'node:assert/strict'
import { ApiError, fetchLaptop, fetchLaptops, postUpgradeOrReplace } from '../src/lib/api.js'

test('fetchLaptops returns normalized pagination fields and trims long query strings', async () => {
  let seenUrl = ''
  const origFetch = globalThis.fetch
  globalThis.fetch = async (url) => {
    seenUrl = String(url)
    return {
      ok: true,
      status: 200,
      json: async () => ({ data: [{ sku: 'LEN-LOQ-15' }], total: 1, current_page: 1, last_page: 1 }),
    }
  }
  try {
    const res = await fetchLaptops({ q: '  legion  ', brand: 'Lenovo' })
    assert.equal(res.total, 1)
    assert.equal(res.rows[0].sku, 'LEN-LOQ-15')
    assert.match(seenUrl, /q=legion/)
    assert.match(seenUrl, /brand=Lenovo/)
  } finally {
    globalThis.fetch = origFetch
  }
})

test('request throws ApiError on invalid JSON payload', async () => {
  const origFetch = globalThis.fetch
  globalThis.fetch = async () => ({
    ok: true,
    status: 200,
    json: async () => {
      throw new SyntaxError('Unexpected token')
    },
  })
  try {
    await assert.rejects(() => fetchLaptop('SKU-1'), (err) => err instanceof ApiError && err.status === 200)
  } finally {
    globalThis.fetch = origFetch
  }
})

test('postUpgradeOrReplace aborts with 408 ApiError on timeout', async () => {
  const origFetch = globalThis.fetch
  globalThis.fetch = (_url, { signal }) =>
    new Promise((_resolve, reject) => {
      signal.addEventListener('abort', () => reject(new DOMException('Aborted', 'AbortError')))
    })
  try {
    await assert.rejects(
      () => postUpgradeOrReplace({ current_price: '100' }, { timeoutMs: 25 }),
      (err) => err instanceof ApiError && err.status === 408,
    )
  } finally {
    globalThis.fetch = origFetch
  }
})
