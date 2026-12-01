// Thin wrapper around fetch for the Budget Buddy REST API.

const BASE_URL = import.meta.env.VITE_API_URL ?? '';
const TOKEN_KEY = 'bb_token';

export function getToken() {
  try {
    return localStorage.getItem(TOKEN_KEY);
  } catch {
    return null;
  }
}

export function setToken(token) {
  try {
    if (token) localStorage.setItem(TOKEN_KEY, token);
    else localStorage.removeItem(TOKEN_KEY);
  } catch {
    // storage unavailable (private mode); session will just not persist
  }
}

export class ApiError extends Error {
  constructor(message, status, detail) {
    super(message);
    this.status = status;
    // The raw `detail` from the response, for errors that carry data
    // (e.g. the possible-duplicate warning includes the existing transaction).
    this.detail = detail;
  }
}

// Turn FastAPI error payloads into one clear sentence (NF3).
export function errorMessage(payload, fallback = 'Something went wrong. Please try again.') {
  const detail = payload?.detail;
  if (typeof detail === 'string') return detail;
  if (typeof detail?.message === 'string') return detail.message;
  if (Array.isArray(detail) && detail.length > 0) {
    return detail
      .map((d) => {
        const field = Array.isArray(d.loc) ? d.loc[d.loc.length - 1] : '';
        const msg = (d.msg ?? '').replace(/^Value error, /, '');
        return field && field !== 'body' ? `${field}: ${msg}` : msg;
      })
      .join(' ');
  }
  return fallback;
}

let onUnauthorized = () => {};
export function setUnauthorizedHandler(fn) {
  onUnauthorized = fn;
}

export async function request(path, { method = 'GET', body, auth = true } = {}) {
  const headers = { 'Content-Type': 'application/json' };
  const token = getToken();
  if (auth && token) headers.Authorization = `Bearer ${token}`;

  const res = await fetch(`${BASE_URL}${path}`, {
    method,
    headers,
    body: body === undefined ? undefined : JSON.stringify(body),
  });

  if (res.status === 204) return null;
  const data = await res.json().catch(() => null);
  if (!res.ok) {
    if (res.status === 401 && auth) onUnauthorized();
    throw new ApiError(errorMessage(data), res.status, data?.detail);
  }
  return data;
}

export const api = {
  register: (email, password) =>
    request('/api/auth/register', { method: 'POST', body: { email, password }, auth: false }),
  login: (email, password) =>
    request('/api/auth/login', { method: 'POST', body: { email, password }, auth: false }),
  logout: () => request('/api/auth/logout', { method: 'POST' }),
  me: () => request('/api/auth/me'),

  listTransactions: (month) =>
    request(`/api/transactions${month ? `?month=${month}` : ''}`),
  // Throws ApiError with status 409 and detail.code === 'possible_duplicate' when a
  // transaction with the same date, amount and category exists. Pass
  // { allowDuplicate: true } to save it anyway.
  createTransaction: (txn, { allowDuplicate = false } = {}) =>
    request(`/api/transactions${allowDuplicate ? '?allow_duplicate=true' : ''}`, {
      method: 'POST',
      body: txn,
    }),
  updateTransaction: (id, txn) => request(`/api/transactions/${id}`, { method: 'PUT', body: txn }),
  deleteTransaction: (id) => request(`/api/transactions/${id}`, { method: 'DELETE' }),

  listBudgets: (month) => request(`/api/budgets?month=${month}`),
  setBudget: (budget) => request('/api/budgets', { method: 'PUT', body: budget }),
  deleteBudget: (id) => request(`/api/budgets/${id}`, { method: 'DELETE' }),

  dashboard: (month) => request(`/api/dashboard?month=${month}`),
};
