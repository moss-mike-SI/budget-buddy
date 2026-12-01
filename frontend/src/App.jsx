import { Navigate, Route, Routes } from 'react-router-dom';
import { useAuth } from './AuthContext';
import NavBar from './components/NavBar';
import AuthPage from './pages/AuthPage';
import Budgets from './pages/Budgets';
import Dashboard from './pages/Dashboard';
import Transactions from './pages/Transactions';

function Protected({ children }) {
  const { user, loading } = useAuth();
  if (loading) return <p className="loading">Loading…</p>;
  return user ? children : <Navigate to="/login" replace />;
}

function GuestOnly({ children }) {
  const { user, loading } = useAuth();
  if (loading) return <p className="loading">Loading…</p>;
  return user ? <Navigate to="/" replace /> : children;
}

export default function App() {
  return (
    <>
      <NavBar />
      <Routes>
        <Route
          path="/login"
          element={
            <GuestOnly>
              {/* key: switching pages starts a fresh form (no leftover email or error) */}
              <AuthPage key="login" mode="login" />
            </GuestOnly>
          }
        />
        <Route
          path="/register"
          element={
            <GuestOnly>
              <AuthPage key="register" mode="register" />
            </GuestOnly>
          }
        />
        <Route
          path="/"
          element={
            <Protected>
              <Dashboard />
            </Protected>
          }
        />
        <Route
          path="/transactions"
          element={
            <Protected>
              <Transactions />
            </Protected>
          }
        />
        <Route
          path="/budgets"
          element={
            <Protected>
              <Budgets />
            </Protected>
          }
        />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </>
  );
}
