import { useCallback, useEffect, useState } from 'react';
import { api } from '../api';
import MonthPicker from '../components/MonthPicker';
import { EXPENSE_CATEGORIES, capitalize, currentMonth, isValidAmount } from '../utils/money';

// F10: set, edit or remove monthly budgets per category.
export default function Budgets() {
  const [month, setMonth] = useState(currentMonth());
  const [budgets, setBudgets] = useState({});
  const [drafts, setDrafts] = useState({});
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');

  const load = useCallback(async () => {
    setError('');
    try {
      const list = await api.listBudgets(month);
      const byCat = Object.fromEntries(list.map((b) => [b.category, b]));
      setBudgets(byCat);
      setDrafts(
        Object.fromEntries(EXPENSE_CATEGORIES.map((c) => [c, byCat[c]?.amount ?? '']))
      );
    } catch (e) {
      setError(e.message);
    }
  }, [month]);

  useEffect(() => {
    load();
  }, [load]);

  const save = async (category) => {
    setMessage('');
    setError('');
    const amount = String(drafts[category] ?? '').trim();
    if (!isValidAmount(amount)) {
      setError(`${capitalize(category)}: enter an amount greater than 0.`);
      return;
    }
    try {
      await api.setBudget({ month, category, amount });
      setMessage(`${capitalize(category)} budget saved.`);
      await load();
    } catch (e) {
      setError(e.message);
    }
  };

  const remove = async (category) => {
    setMessage('');
    try {
      await api.deleteBudget(budgets[category].id);
      setMessage(`${capitalize(category)} budget removed.`);
      await load();
    } catch (e) {
      setError(e.message);
    }
  };

  return (
    <main>
      <div className="page-head">
        <h1>Budgets</h1>
        <MonthPicker month={month} onChange={setMonth} />
      </div>
      {message && <p className="success">{message}</p>}
      {error && (
        <p role="alert" className="error">
          {error}
        </p>
      )}
      <section className="card">
        <table>
          <thead>
            <tr>
              <th>Category</th>
              <th>Monthly budget ($)</th>
              <th />
            </tr>
          </thead>
          <tbody>
            {EXPENSE_CATEGORIES.map((c) => (
              <tr key={c}>
                <td>{capitalize(c)}</td>
                <td>
                  <input
                    aria-label={`${c} budget`}
                    inputMode="decimal"
                    placeholder="Not set"
                    value={drafts[c] ?? ''}
                    onChange={(e) => setDrafts((d) => ({ ...d, [c]: e.target.value }))}
                  />
                </td>
                <td className="row-actions">
                  <button type="button" onClick={() => save(c)}>
                    {budgets[c] ? 'Update' : 'Set'}
                  </button>
                  {budgets[c] && (
                    <button type="button" className="danger" onClick={() => remove(c)}>
                      Remove
                    </button>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
    </main>
  );
}
