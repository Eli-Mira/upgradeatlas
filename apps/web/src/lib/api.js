// Single place that talks to the Laravel API. Nothing else calls fetch directly.

const BASE =
  (typeof import.meta !== 'undefined' && import.meta.env && import.meta.env.VITE_API_BASE) ||
  '/api/v1'
const DEFAULT_TIMEOUT_MS = 10_000

class ApiError extends Error {
  constructor(message, status) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

async function fetchWithTimeout(url, { method = 'GET', headers, body, signal, timeoutMs = DEFAULT_TIMEOUT_MS } = {}) {
  const controller = new AbortController()
  const onExternalAbort = () => controller.abort(signal.reason)
  if (signal) {
    if (signal.aborted) {
      controller.abort(signal.reason)
    } else {
      signal.addEventListener('abort', onExternalAbort, { once: true })
    }
  }
  const timer = setTimeout(() => controller.abort(new Error('Request timed out')), timeoutMs)
  try {
    return await fetch(url, { method, headers, body, signal: controller.signal })
  } catch (err) {
    if (controller.signal.aborted && !signal?.aborted) {
      throw new ApiError('Request timed out', 408)
    }
    throw err
  } finally {
    clearTimeout(timer)
    if (signal) signal.removeEventListener('abort', onExternalAbort)
  }
}

async function parseJsonOrThrow(response, label) {
  try {
    return await response.json()
  } catch {
    throw new ApiError(`Invalid JSON response: ${label}`, response.status)
  }
}

async function request(path, { signal, timeoutMs } = {}) {
  const response = await fetchWithTimeout(`${BASE}${path}`, {
    signal,
    timeoutMs,
    headers: { Accept: 'application/json' },
  })
  if (!response.ok) {
    throw new ApiError(`Request failed: ${path}`, response.status)
  }
  return parseJsonOrThrow(response, path)
}

/** Laravel paginator -> { rows, total, currentPage, lastPage }. */
export async function fetchLaptops({ q, page = 1, perPage = 24, minRamGb, brand, useCase, maxPrice, signal } = {}) {
  const params = new URLSearchParams({ page: String(page), per_page: String(perPage) })
  if (q) params.set('q', String(q).trim().slice(0, 120))
  if (minRamGb) params.set('min_ram_gb', String(minRamGb))
  if (brand) params.set('brand', String(brand).trim().slice(0, 60))
  if (useCase) params.set('use_case', String(useCase).trim().slice(0, 60))
  if (maxPrice) params.set('max_price', String(maxPrice))
  const payload = await request(`/laptops?${params.toString()}`, { signal })
  return {
    rows: payload.data ?? [],
    total: payload.total ?? 0,
    currentPage: payload.current_page ?? 1,
    lastPage: payload.last_page ?? 1,
  }
}

export async function fetchLaptop(partNumber, { signal } = {}) {
  return request(`/laptops/${encodeURIComponent(partNumber)}`, { signal })
}

export async function fetchUpgrades(partNumber, { signal } = {}) {
  return request(`/laptops/${encodeURIComponent(partNumber)}/upgrades`, { signal })
}

/**
 * Cost comparison. The server owns the arithmetic; the client only sends
 * validated decimal strings and renders the returned decimal strings.
 */
export async function postUpgradeOrReplace(body, { signal, timeoutMs } = {}) {
  const response = await fetchWithTimeout(`${BASE}/upgrade-or-replace`, {
    method: 'POST',
    signal,
    timeoutMs,
    headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
    body: JSON.stringify(body),
  })
  if (!response.ok) {
    throw new ApiError('Cost calculation failed', response.status)
  }
  return parseJsonOrThrow(response, '/upgrade-or-replace')
}

export { ApiError }
