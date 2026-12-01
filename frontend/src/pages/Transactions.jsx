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
  // Set while the "possible duplicate" warning is showing: { existing, decide }.
  const [duplicate, setDuplicate] = useState(null);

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

  // Shows the warning and resolves to true ("Add anyway") or false ("Cancel").
  const askAboutDuplicate = (existing) =>
    new Promise((resolve) => setDuplicate({ existing, decide: resolve }));

  const handleAdd = async (txn) => {
    try {
      await api.createTransaction(txn);
    } catch (e) {
      if (e.status !== 409 || e.detail?.code !== 'possible_duplicate') throw e;
      const addAnyway = await askAboutDuplicate(e.detail.existing);
      setDuplicate(null);
      // Throwing keeps the form filled in, so the user can correct it and resubmit.
      if (!addAnyway) throw new Error('Transaction not added.');
      await api.createTransaction(txn, { allowDuplicate: true });
    }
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
          <TransactionForm onSubmit={handleAdd} awaitingChoice={Boolean(duplicate)} />
          {duplicate && (
            <div role="alertdialog" aria-labelledby="dup-title" className="card">
              <p id="dup-title">
                <strong>This looks like a duplicate.</strong> You already have a{' '}
                {capitalize(duplicate.existing.category)} transaction of{' '}
                {formatMoney(duplicate.existing.amount)} on {duplicate.existing.date}
                {duplicate.existing.description ? ` ("${duplicate.existing.description}")` : ''}.
              </p>
              <div className="row-actions">
                <button type="button" onClick={() => duplicate.decide(true)}>
                  Add anyway
                </button>
                <button type="button" className="secondary" onClick={() => duplicate.decide(false)}>
                  Cancel
                </button>
              </div>
            </div>
          )}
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
