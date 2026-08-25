export function fmtMoney(value, currency = 'USD') {
  if (value == null || isNaN(value)) return '—'
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency,
    maximumFractionDigits: 2,
  }).format(value)
}

export function fmtPct(value) {
  if (value == null || isNaN(value)) return '0%'
  return `${value > 0 ? '+' : ''}${value}%`
}
