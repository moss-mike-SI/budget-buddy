import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter } from 'react-router-dom';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { api } from '../api';
import { AuthProvider } from '../AuthContext';
import AuthPage from './AuthPage';
import Dashboard from './Dashboard';
import Transactions from './Transactions';

vi.mock('../api', async (importOriginal) => {
  const actual = await importOriginal();
  const stub = Object.fromEntries(Object.keys(actual.api).map((k) => [k, vi.fn()]));
  return { ...actual, api: stub };
});

const renderWithProviders = (ui) =>
  render(
    <MemoryRouter future={{ v7_startTransition: true, v7_relativeSplatPath: true }}>
      <AuthProvider>{ui}</AuthProvider>
    </MemoryRouter>,
  );

beforeEach(() => {
  Object.values(api).forEach((fn) => fn.mockReset());
});

describe('AuthPage', () => {
  it('shows the server error for invalid credentials (F3)', async () => {
    const { ApiError } = await vi.importActual('../api');
    api.login.mockRejectedValue(new ApiError('Invalid email or password.', 401));
    renderWithProviders(<AuthPage mode="login" />);
    const user = userEvent.setup();
    await user.type(screen.getByLabelText('Email'), 'a@example.com');
    await user.type(screen.getByLabelText('Password'), 'nope');
    await user.click(screen.getByRole('button', { name: 'Log in' }));
    expect(await screen.findByRole('alert')).toHaveTextContent('Invalid email or password.');
  });

  it('blocks registration when passwords do not match', async () => {
    renderWithProviders(<AuthPage mode="register" />);
    const user = userEvent.setup();
    await user.type(screen.getByLabelText('Email'), 'a@example.com');
    await user.type(screen.getByLabelText('Password'), 'Secur3Pass');
    await user.type(screen.getByLabelText('Confirm password'), 'Different1');
    await user.click(screen.getByRole('button', { name: 'Create account' }));
    expect(screen.getByRole('alert')).toHaveTextContent('Passwords do not match.');
    expect(api.register).not.toHaveBeenCalled();
  });

  it('registers then logs in', async () => {
    api.register.mockResolvedValue({ id: 1, email: 'a@example.com' });
    api.login.mockResolvedValue({ access_token: 'tok' });
    api.me.mockResolvedValue({ id: 1, email: 'a@example.com' });
    renderWithProviders(<AuthPage mode="register" />);
    const user = userEvent.setup();
    await user.type(screen.getByLabelText('Email'), 'a@example.com');
    await user.type(screen.getByLabelText('Password'), 'Secur3Pass');
    await user.type(screen.getByLabelText('Confirm password'), 'Secur3Pass');
    await user.click(screen.getByRole('button', { name: 'Create account' }));
    await waitFor(() => expect(api.login).toHaveBeenCalledWith('a@example.com', 'Secur3Pass'));
    expect(api.register).toHaveBeenCalledWith('a@example.com', 'Secur3Pass');
  });
});

describe('Dashboard', () => {
  it('shows totals and over-budget alerts (F11, F12)', async () => {
    api.dashboard.mockResolvedValue({
      month: '2026-11',
      total_income: '3000.00',
      total_expenses: '1385.00',
      net: '1615.00',
      total_budget: '350.00',
      transaction_count: 4,
      alerts: ['You are over your entertainment budget by $15.00.'],
      categories: [
        { category: 'entertainment', budget: '50.00', spent: '65.00', remaining: '-15.00', over_budget: true },
      ],
    });
    renderWithProviders(<Dashboard />);
    expect(await screen.findByText('$3,000.00')).toBeInTheDocument();
    expect(screen.getByText('$1,385.00')).toBeInTheDocument();
    expect(screen.getByRole('alert')).toHaveTextContent('over your entertainment budget');
  });

  it('shows an empty state for a month with no data', async () => {
    api.dashboard.mockResolvedValue({
      month: '2026-01',
      total_income: '0.00',
      total_expenses: '0.00',
      net: '0.00',
      total_budget: '0.00',
      transaction_count: 0,
      alerts: [],
      categories: [],
    });
    renderWithProviders(<Dashboard />);
    expect(await screen.findByText(/No spending or budgets/)).toBeInTheDocument();
  });
});

describe('Transactions', () => {
  const txn = {
    id: 7,
    type: 'expense',
    category: 'food',
    amount: '12.00',
    description: 'Pizza',
    date: '2026-11-03',
  };

  it('does not delete when the user cancels the confirmation (UC-006 alt flow)', async () => {
    api.listTransactions.mockResolvedValue([txn]);
    renderWithProviders(<Transactions confirmFn={() => false} />);
    await userEvent.setup().click(await screen.findByRole('button', { name: 'Delete' }));
    expect(api.deleteTransaction).not.toHaveBeenCalled();
  });

  it('deletes after confirmation and reloads', async () => {
    api.listTransactions.mockResolvedValueOnce([txn]).mockResolvedValue([]);
    api.deleteTransaction.mockResolvedValue(null);
    renderWithProviders(<Transactions confirmFn={() => true} />);
    await userEvent.setup().click(await screen.findByRole('button', { name: 'Delete' }));
    await waitFor(() => expect(api.deleteTransaction).toHaveBeenCalledWith(7));
    expect(await screen.findByText('No transactions for this month.')).toBeInTheDocument();
  });

  it('opens the editor with the selected transaction', async () => {
    api.listTransactions.mockResolvedValue([txn]);
    renderWithProviders(<Transactions />);
    await userEvent.setup().click(await screen.findByRole('button', { name: 'Edit' }));
    expect(screen.getByRole('heading', { name: 'Edit transaction' })).toBeInTheDocument();
    expect(screen.getByLabelText('Description')).toHaveValue('Pizza');
  });

  describe('duplicate warning (UC-004 alternative flow)', () => {
    const duplicateError = async () => {
      const { ApiError } = await vi.importActual('../api');
      return new ApiError('A transaction with the same date, amount and category already exists.', 409, {
        code: 'possible_duplicate',
        existing: txn,
      });
    };

    const submitSameTransaction = async (user) => {
      await user.type(screen.getByLabelText('Amount ($)'), '12.00');
      await user.type(screen.getByLabelText('Description'), 'Pizza');
      await user.click(screen.getByRole('button', { name: 'Add' }));
    };

    it('shows the warning and saves with allowDuplicate after "Add anyway"', async () => {
      api.listTransactions.mockResolvedValue([txn]);
      api.createTransaction.mockRejectedValueOnce(await duplicateError()).mockResolvedValueOnce({});
      renderWithProviders(<Transactions />);
      const user = userEvent.setup();
      await screen.findByText('Pizza');
      await submitSameTransaction(user);

      expect(await screen.findByRole('alertdialog')).toHaveTextContent('This looks like a duplicate.');
      // The form isn't saving while it waits for the user's choice.
      expect(screen.getByRole('button', { name: 'Add' })).toBeInTheDocument();

      await user.click(screen.getByRole('button', { name: 'Add anyway' }));
      await waitFor(() => expect(api.createTransaction).toHaveBeenCalledTimes(2));
      expect(api.createTransaction.mock.calls[1][1]).toEqual({ allowDuplicate: true });
      await waitFor(() => expect(screen.queryByRole('alertdialog')).not.toBeInTheDocument());
    });

    it('does not save when the user cancels', async () => {
      api.listTransactions.mockResolvedValue([txn]);
      api.createTransaction.mockRejectedValueOnce(await duplicateError());
      renderWithProviders(<Transactions />);
      const user = userEvent.setup();
      await screen.findByText('Pizza');
      await submitSameTransaction(user);

      await user.click(await screen.findByRole('button', { name: 'Cancel' }));
      expect(await screen.findByText('Transaction not added.')).toBeInTheDocument();
      expect(api.createTransaction).toHaveBeenCalledTimes(1);
      expect(screen.getByLabelText('Amount ($)')).toHaveValue('12.00');
    });
  });
});
