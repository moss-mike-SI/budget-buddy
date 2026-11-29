import { describe, expect, it, vi } from 'vitest';
import { api, errorMessage, setToken } from './api';

function mockFetch(status, body) {
  return vi.spyOn(globalThis, 'fetch').mockResolvedValue({
    ok: status >= 200 && status < 300,
    status,
    json: () => Promise.resolve(body),
  });
}

describe('errorMessage', () => {
  it('uses string detail as-is', () => {
    expect(errorMessage({ detail: 'Invalid email or password.' })).toBe('Invalid email or password.');
  });
  it('flattens FastAPI validation errors into a readable sentence', () => {
    const payload = {
      detail: [{ loc: ['body', 'password'], msg: 'Value error, Password must contain a number' }],
    };
    expect(errorMessage(payload)).toBe('password: Password must contain a number');
  });
  it('falls back when no detail', () => {
    expect(errorMessage(null, 'fallback')).toBe('fallback');
  });
});

describe('request', () => {
  it('sends the bearer token when logged in', async () => {
    setToken('abc123');
    const fetchSpy = mockFetch(200, []);
    await api.listTransactions('2026-11');
    const [url, opts] = fetchSpy.mock.calls[0];
    expect(url).toBe('/api/transactions?month=2026-11');
    expect(opts.headers.Authorization).toBe('Bearer abc123');
  });

  it('does not send a token for login', async () => {
    setToken('abc123');
    const fetchSpy = mockFetch(200, { access_token: 't' });
    await api.login('a@b.com', 'pw');
    expect(fetchSpy.mock.calls[0][1].headers.Authorization).toBeUndefined();
  });

  it('throws an ApiError with the server message', async () => {
    mockFetch(401, { detail: 'Invalid email or password.' });
    await expect(api.login('a@b.com', 'bad')).rejects.toMatchObject({
      message: 'Invalid email or password.',
      status: 401,
    });
  });

  it('returns null for 204 responses', async () => {
    mockFetch(204, null);
    await expect(api.deleteTransaction(1)).resolves.toBeNull();
  });
});
