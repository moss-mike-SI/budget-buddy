import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { api } from '../api';
import MonthPicker from '../components/MonthPicker';
import { capitalize, currentMonth, formatMoney } from '../utils/money';

// UC-007 View Dashboard, UC-008 View Transaction Month, F11 over-budget alerts.
export default function Dashboard() {
  const [month, setMonth] = useState(currentMonth());
  const [summary, setSummary] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => {
    let active = true;
    setError('');
    api
      .dashboard(month)
      .then((s) => active && setSummary(s))
      .catch((e) => active && setError(e.message));
    return () => {
      active = false;
    };
  }, [month]);

  return (
    <main>
      <div className="page-head">
        <h1>Dashboard</h1>
        <MonthPicker month={month} onChange={setMonth} />
      </div>

      {error && (
        <p role="alert" className="error">
          {error}
        </p>
      )}

      {summary && (
        <>
          {summary.alerts.map((a) => (
            <p key={a} role="alert" className="alert">
              ⚠ {a}
            </p>
          ))}

          <section className="tiles">
            <div className="card tile">
              <span>Income</span>
              <strong className="pos">{formatMoney(summary.total_income)}</strong>
            </div>
            <div className="card tile">
              <span>Expenses</span>
              <strong className="neg">{formatMoney(summary.total_expenses)}</strong>
            </div>
            <div className="card tile">
              <span>Net</span>
              <strong>{formatMoney(summary.net)}</strong>
            </div>
            <div className="card tile">
              <span>Total budget</span>
              <strong>{formatMoney(summary.total_budget)}</strong>
            </div>
          </section>

          <section className="card">
            <h2>Spending by category</h2>
            {summary.categories.length === 0 ? (
              <p className="empty">
                No spending or budgets for this month yet.{' '}
                <Link to="/transactions">Add a transaction</Link> or{' '}
                <Link to="/budgets">set a budget</Link>.
              </p>
            ) : (
              <table>
                <thead>
                  <tr>
                    <th>Category</th>
                    <th>Spent</th>
                    <th>Budget</th>
                    <th>Remaining</th>
                    <th aria-label="progress" />
                  </tr>
                </thead>
                <tbody>
                  {summary.categories.map((c) => {
                    const pct = c.budget
                      ? Math.min(100, (Number(c.spent) / Number(c.budget)) * 100)
                      : 0;
                    return (
                      <tr key={c.category} className={c.over_budget ? 'over' : ''}>
                        <td>{capitalize(c.category)}</td>
                        <td>{formatMoney(c.spent)}</td>
                        <td>{formatMoney(c.budget)}</td>
                        <td>{formatMoney(c.remaining)}</td>
                        <td className="bar-cell">
                          {c.budget && (
                            <div className="bar" aria-hidden="true">
                              <div style={{ width: `${pct}%` }} />
                            </div>
                          )}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            )}
            <p className="muted">{summary.transaction_count} transaction(s) this month.</p>
          </section>
        </>
      )}
    </main>
  );
}
