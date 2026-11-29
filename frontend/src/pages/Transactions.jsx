import { useCallback, useEffect, useState } from 'react';
import { api } from '../api';
import MonthPicker from '../components/MonthPicker';
import TransactionForm from '../components/TransactionForm';
import { capitalize, currentMonth, formatMoney } from '../utils/money';

// UC-004 add, UC-005 edit, UC-006 delete, UC-008 view by month.
export default function Transactions({ confirmFn = (msg) => window.confirm(msg) }) {
  const [month, setMonth] = useState(currentMonth());
  const [items, setItems] = useState([]);
  const [editing, setEditing] = useState(null);
  const [error, setError] = useState('');

  const load = useCallback(() => {
    setError('');
    return api
      .listTransactions(month)
      .then(setItems)
      .catch((e) => setError(e.message));
  }, [month]);

  useEffect(() => {
    load();
  }, [load]);

  const handleAdd = async (txn) => {
    await api.createTransaction(txn);
    await load();
  };

  const handleEdit = async (txn) => {
    await api.updateTransaction(editing.id, txn);
    setEditing(null);
    await load();
  };

  const handleDelete = async (txn) => {
    if (!confirmFn(`Delete "${txn.description || capitalize(txn.category)}" (${formatMoney(txn.amount)})?`)) {
      return; // UC-006 alternative flow: user chose not to delete
    }
    try {
      await api.deleteTransaction(txn.id);
      await load();
    } catch (e) {
      setError(e.message);
    }
  };

  return (
    <main>
      <div className="page-head">
        <h1>Transactions</h1>
        <MonthPicker month={month} onChange={setMonth} />
      </div>

      {editing ? (
        <>
          <h2>Edit transaction</h2>
          <TransactionForm
            key={editing.id}
            initial={editing}
            submitLabel="Save changes"
            onSubmit={handleEdit}
            onCancel={() => setEditing(null)}
          />
        </>
      ) : (
        <>
          <h2>Add transaction</h2>
          <TransactionForm onSubmit={handleAdd} />
        </>
      )}

      {error && (
        <p role="alert" className="error">
          {error}
        </p>
      )}

      <section className="card">
        {items.length === 0 ? (
          <p className="empty">No transactions for this month.</p>
        ) : (
          <table>
            <thead>
              <tr>
                <th>Date</th>
                <th>Description</th>
                <th>Category</th>
                <th>Amount</th>
                <th />
              </tr>
            </thead>
            <tbody>
              {items.map((t) => (
                <tr key={t.id}>
                  <td>{t.date}</td>
                  <td>{t.description}</td>
                  <td>{capitalize(t.category)}</td>
                  <td className={t.type === 'income' ? 'pos' : 'neg'}>
                    {t.type === 'income' ? '+' : '−'}
                    {formatMoney(t.amount)}
                  </td>
                  <td className="row-actions">
                    <button type="button" className="secondary" onClick={() => setEditing(t)}>
                      Edit
                    </button>
                    <button type="button" className="danger" onClick={() => handleDelete(t)}>
                      Delete
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </section>
    </main>
  );
}
