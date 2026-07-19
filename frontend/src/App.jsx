import React, { useState } from 'react';
import { BrowserRouter as Router, Routes, Route, Link, useNavigate, Navigate } from 'react-router-dom';
import { BookOpen, BarChart2, Activity, Cpu, Target, LogOut, CheckSquare } from 'lucide-react';
import Dashboard from './pages/Dashboard';
import Login from './pages/Login';
import DataEntry from './pages/DataEntry';
import Simulation from './pages/Simulation';

const Layout = ({ children, onLogout, user }) => {
  return (
    <div className="app-container">
      <div className="sidebar animate-fade-in">
        <div style={{ padding: '0 16px', marginBottom: '30px' }}>
          <h2 className="gradient-text" style={{ fontSize: '1.5rem', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Cpu size={24} color="#3b82f6" />
            LearnBase AI
          </h2>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem', marginTop: '4px' }}>
            {user?.name || "Student Portal"}
          </p>
        </div>
        
        <div className="nav-links">
          <Link to="/" className="nav-link"><BarChart2 size={20} /> Dashboard</Link>
          <Link to="/data" className="nav-link"><CheckSquare size={20} /> Data Entry</Link>
          <Link to="/simulation" className="nav-link"><Activity size={20} /> Digital Twin & AI</Link>
        </div>
        
        <div style={{ marginTop: 'auto' }}>
          <button className="nav-link" style={{ width: '100%', background: 'none', border: 'none', textAlign: 'left', cursor: 'pointer', paddingBottom: '20px' }} onClick={onLogout}>
            <LogOut size={20} /> Sign Out
          </button>
        </div>
      </div>
      <div className="content-area">
        {children}
      </div>
    </div>
  );
};

export default function App() {
  const [user, setUser] = useState(() => {
    const saved = localStorage.getItem('user');
    return saved ? JSON.parse(saved) : null;
  });

  const handleLogin = (userData) => {
    localStorage.setItem('user', JSON.stringify(userData));
    setUser(userData);
  };

  const handleLogout = () => {
    localStorage.removeItem('user');
    setUser(null);
  };

  if (!user) {
    return <Login onLogin={handleLogin} />;
  }

  return (
    <Router>
      <Layout onLogout={handleLogout} user={user}>
        <Routes>
          <Route path="/" element={<Dashboard user={user} />} />
          <Route path="/data" element={<DataEntry user={user} />} />
          <Route path="/simulation" element={<Simulation user={user} />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </Layout>
    </Router>
  );
}
