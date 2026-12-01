import { NavLink, useNavigate } from 'react-router-dom';
import { useAuth } from '../AuthContext';

export default function NavBar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = async () => {
    await logout();
    navigate('/login');
  };

  return (
    <header className="navbar">
      <span className="brand">Budget Buddy</span>
      {user && (
        <>
          <nav>
            <NavLink to="/">Dashboard</NavLink>
            <NavLink to="/transactions">Transactions</NavLink>
            <NavLink to="/budgets">Budgets</NavLink>
          </nav>
          <span className="user">{user.email}</span>
          <button type="button" className="secondary" onClick={handleLogout}>
            Log out
          </button>
        </>
      )}
    </header>
  );
}
