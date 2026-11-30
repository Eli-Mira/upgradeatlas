/** Split "/laptops/EX-C15-01" into { name: 'laptops', param: 'EX-C15-01' }. */
export function matchRoute(path) {
  const segments = path.split('/').filter(Boolean)
  return { name: segments[0] ?? 'home', param: segments[1] ? decodeURIComponent(segments[1]) : null }
}