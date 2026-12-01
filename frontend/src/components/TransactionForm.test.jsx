import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { describe, expect, it, vi } from 'vitest';
import TransactionForm from './TransactionForm';

describe('TransactionForm', () => {
  it('submits a valid expense', async () => {
    const onSubmit = vi.fn().mockResolvedValue();
    render(<TransactionForm onSubmit={onSubmit} />);
    const user = userEvent.setup();

    await user.selectOptions(screen.getByLabelText('Category'), 'transportation');
    await user.type(screen.getByLabelText('Amount ($)'), '42.10');
    await user.type(screen.getByLabelText('Description'), 'Gas');
    await user.click(screen.getByRole('button', { name: 'Add' }));

    expect(onSubmit).toHaveBeenCalledWith(
      expect.objectContaining({
        type: 'expense',
        category: 'transportation',
        amount: '42.10',
        description: 'Gas',
      }),
    );
  });

  it('switches category to income when type is income', async () => {
    const onSubmit = vi.fn().mockResolvedValue();
    render(<TransactionForm onSubmit={onSubmit} />);
    const user = userEvent.setup();

    await user.selectOptions(screen.getByLabelText('Type'), 'income');
    expect(screen.getByLabelText('Category')).toHaveValue('income');
    expect(screen.getByLabelText('Category')).toBeDisabled();
  });

  it('shows a clear error and does not submit an invalid amount', async () => {
    const onSubmit = vi.fn();
    render(<TransactionForm onSubmit={onSubmit} />);
    const user = userEvent.setup();

    await user.type(screen.getByLabelText('Amount ($)'), '-3');
    await user.click(screen.getByRole('button', { name: 'Add' }));

    expect(onSubmit).not.toHaveBeenCalled();
    expect(screen.getByRole('alert')).toHaveTextContent('greater than 0');
  });

  it('shows the server error message when saving fails', async () => {
    const onSubmit = vi.fn().mockRejectedValue(new Error('Transaction not found.'));
    render(<TransactionForm onSubmit={onSubmit} />);
    const user = userEvent.setup();

    await user.type(screen.getByLabelText('Amount ($)'), '5');
    await user.click(screen.getByRole('button', { name: 'Add' }));

    expect(await screen.findByRole('alert')).toHaveTextContent('Transaction not found.');
  });

  it('prefills values when editing and supports cancel', async () => {
    const onCancel = vi.fn();
    render(
      <TransactionForm
        initial={{ type: 'expense', category: 'food', amount: '9.99', description: 'Lunch', date: '2026-11-02' }}
        submitLabel="Save changes"
        onSubmit={vi.fn()}
        onCancel={onCancel}
      />,
    );
    expect(screen.getByLabelText('Amount ($)')).toHaveValue('9.99');
    expect(screen.getByLabelText('Description')).toHaveValue('Lunch');
    await userEvent.setup().click(screen.getByRole('button', { name: 'Cancel' }));
    expect(onCancel).toHaveBeenCalled();
  });

  it('defaults the date to the local day in the evening (not tomorrow in UTC)', () => {
    vi.useFakeTimers({ toFake: ['Date'] });
    vi.setSystemTime(new Date(2026, 10, 30, 22, 41)); // Nov 30, 10:41 PM local
    try {
      render(<TransactionForm onSubmit={vi.fn()} />);
      expect(screen.getByLabelText('Date')).toHaveValue('2026-11-30');
    } finally {
      vi.useRealTimers();
    }
  });
});
