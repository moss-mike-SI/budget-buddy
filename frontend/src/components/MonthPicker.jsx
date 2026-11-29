import { monthLabel, shiftMonth } from '../utils/money';

export default function MonthPicker({ month, onChange }) {
  return (
    <div className="month-picker">
      <button
        type="button"
        className="secondary"
        aria-label="Previous month"
        onClick={() => onChange(shiftMonth(month, -1))}
      >
        ‹
      </button>
      <input
        type="month"
        aria-label="Month"
        value={month}
        onChange={(e) => e.target.value && onChange(e.target.value)}
      />
      <span className="month-label">{monthLabel(month)}</span>
      <button
        type="button"
        className="secondary"
        aria-label="Next month"
        onClick={() => onChange(shiftMonth(month, 1))}
      >
        ›
      </button>
    </div>
  );
}
