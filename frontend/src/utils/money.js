// Formatting and validation helpers. Amounts travel as strings so we never
// do floating-point arithmetic on money in the browser (NF5).

export const EXPENSE_CATEGORIES = [
  'food',
  'housing',
  'transportation',
  'entertainment',
  'utilities',
];

const usd = new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' });

export function formatMoney(value) {
  if (value === null || value === undefined || value === '') return '—';
  const n = Number(value);
  return Number.isFinite(n) ? usd.format(n) : '—';
}

// Valid: positive, at most two decimal places, e.g. "12", "12.5", "12.50".
export function isValidAmount(value) {
  const s = String(value ?? '').trim();
  return /^\d{1,10}(\.\d{1,2})?$/.test(s) && Number(s) > 0;
}

// YYYY-MM-DD in the user's local time zone. (toISOString() is UTC, which is
// already "tomorrow" in the evening in the Americas.)
export function localDate(today = new Date()) {
  const m = String(today.getMonth() + 1).padStart(2, '0');
  const d = String(today.getDate()).padStart(2, '0');
  return `${today.getFullYear()}-${m}-${d}`;
}

export function currentMonth(today = new Date()) {
  const m = String(today.getMonth() + 1).padStart(2, '0');
  return `${today.getFullYear()}-${m}`;
}

export function shiftMonth(month, delta) {
  const [y, m] = month.split('-').map(Number);
  const d = new Date(y, m - 1 + delta, 1);
  return currentMonth(d);
}

export function monthLabel(month) {
  const [y, m] = month.split('-').map(Number);
  return new Date(y, m - 1, 1).toLocaleString('en-US', { month: 'long', year: 'numeric' });
}

export function capitalize(s) {
  return s ? s[0].toUpperCase() + s.slice(1) : s;
}
