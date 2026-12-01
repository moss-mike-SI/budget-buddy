import { useState } from 'react';
import { EXPENSE_CATEGORIES, capitalize, isValidAmount } from '../utils/money';

const today = () => new Date().toISOString().slice(0, 10);

const EMPTY = {
  type: 'expense',
  category: 'food',
  amount: '',
  description: '',
  date: today(),
};

// Used both to add (UC-004) and edit (UC-005) a transaction.
export default function TransactionForm({
  initial,
  onSubmit,
  onCancel,
  submitLabel = 'Add',
  // True while the parent is waiting on the user (e.g. the duplicate warning):
  // the request isn't running, so don't show "Saving…".
  awaitingChoice = false,
}) {
  const [form, setForm] = useState(() => ({ ...EMPTY, ...initial }));
  const [error, setError] = useState('');
  const [saving, setSaving] = useState(false);

  const update = (field) => (e) => {
    const value = e.target.value;
    setForm((f) => {
      const next = { ...f, [field]: value };
      if (field === 'type') next.category = value === 'income' ? 'income' : 'food';
      return next;
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!isValidAmount(form.amount)) {
      setError('Enter an amount greater than 0 with at most two decimal places.');
      return;
    }
    if (!form.date) {
      setError('Choose a date.');
      return;
    }
    setError('');
    setSaving(true);
    try {
      await onSubmit({ ...form, amount: String(form.amount).trim() });
      if (!initial) setForm({ ...EMPTY, date: form.date });
    } catch (err) {
      setError(err.message);
    } finally {
      setSaving(false);
    }
  };

  return (
    <form className="card form-grid" onSubmit={handleSubmit} aria-label="transaction form">
      <label>
        Type
        <select value={form.type} onChange={update('type')}>
          <option value="expense">Expense</option>
          <option value="income">Income</option>
        </select>
      </label>
      <label>
        Category
        <select
          value={form.category}
          onChange={update('category')}
          disabled={form.type === 'income'}
        >
          {form.type === 'income' ? (
            <option value="income">Income</option>
          ) : (
            EXPENSE_CATEGORIES.map((c) => (
              <option key={c} value={c}>
                {capitalize(c)}
              </option>
            ))
          )}
        </select>
      </label>
      <label>
        Amount ($)
        <input
          inputMode="decimal"
          placeholder="0.00"
          value={form.amount}
          onChange={update('amount')}
        />
      </label>
      <label>
        Date
        <input type="date" value={form.date} onChange={update('date')} />
      </label>
      <label className="span-2">
        Description
        <input
          maxLength={255}
          placeholder="e.g. Groceries"
          value={form.description}
          onChange={update('description')}
        />
      </label>
      {error && (
        <p role="alert" className="error span-2">
          {error}
        </p>
      )}
      <div className="actions span-2">
        <button type="submit" disabled={saving}>
          {saving && !awaitingChoice ? 'Saving…' : submitLabel}
        </button>
        {onCancel && (
          <button type="button" className="secondary" onClick={onCancel}>
            Cancel
          </button>
        )}
      </div>
    </form>
  );
}
