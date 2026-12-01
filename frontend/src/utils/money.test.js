import { describe, expect, it } from 'vitest';
import { capitalize, currentMonth, formatMoney, isValidAmount, localDate, monthLabel, shiftMonth } from './money';

describe('formatMoney', () => {
  it('formats decimal strings as USD', () => {
    expect(formatMoney('1234.5')).toBe('$1,234.50');
    expect(formatMoney('-30.00')).toBe('-$30.00');
  });
  it('shows a dash for missing values', () => {
    expect(formatMoney(null)).toBe('—');
    expect(formatMoney('abc')).toBe('—');
  });
});

describe('isValidAmount', () => {
  it.each(['1', '12.5', '12.50', '0.01'])('accepts %s', (v) => {
    expect(isValidAmount(v)).toBe(true);
  });
  it.each(['', '0', '0.00', '-5', '1.234', 'abc', '1e3'])('rejects %s', (v) => {
    expect(isValidAmount(v)).toBe(false);
  });
});

describe('month helpers', () => {
  it('builds YYYY-MM for the current month', () => {
    expect(currentMonth(new Date(2026, 0, 15))).toBe('2026-01');
  });
  it('shifts across year boundaries', () => {
    expect(shiftMonth('2026-12', 1)).toBe('2027-01');
    expect(shiftMonth('2026-01', -1)).toBe('2025-12');
  });
  it('labels months', () => {
    expect(monthLabel('2026-11')).toBe('November 2026');
  });
  it('capitalizes', () => {
    expect(capitalize('food')).toBe('Food');
  });
});

describe('localDate', () => {
  it('uses the local calendar day, not UTC', () => {
    // 10:41 PM on Nov 30 local time; in UTC this can already be Dec 1.
    expect(localDate(new Date(2026, 10, 30, 22, 41))).toBe('2026-11-30');
  });
  it('pads month and day', () => {
    expect(localDate(new Date(2026, 0, 5))).toBe('2026-01-05');
  });
});
