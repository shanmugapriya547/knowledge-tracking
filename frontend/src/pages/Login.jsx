import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Cpu, Lock, User } from 'lucide-react';

export default function Login({ onLogin }) {
  const [username, setUsername] = useState('student0');
  const [password, setPassword] = useState('password');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const [students, setStudents] = useState([]);

  useEffect(() => {
    // Optionally fetch available mock students for easier demo UX
    axios.get('http://localhost:5000/api/students')
      .then(res => setStudents(res.data.slice(0, 5))) // Just get first 5 for the demo selector
      .catch(err => console.log('Backend not ready or students missing'));
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    
    try {
      const response = await axios.post('http://localhost:5000/api/login', {
        username,
        password
      });
      
      if (response.data.success) {
        onLogin(response.data.user);
      }
    } catch (err) {
      setError('Invalid credentials or backend not reachable');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app-container" style={{ alignItems: 'center', justifyContent: 'center', background: 'var(--bg-dark)' }}>
      <div className="glass-panel animate-fade-in" style={{ width: '400px', maxWidth: '90%' }}>
        <div style={{ textAlign: 'center', marginBottom: '32px' }}>
          <Cpu size={48} color="var(--accent-primary)" style={{ marginBottom: '16px' }} />
          <h1 className="gradient-text">LearnBase AI</h1>
          <p style={{ color: 'var(--text-muted)', marginTop: '8px' }}>Predictive Student Platform</p>
        </div>
        
        {error && (
          <div style={{ background: 'rgba(239, 68, 68, 0.1)', border: '1px solid var(--danger)', color: 'var(--danger)', padding: '12px', borderRadius: '8px', marginBottom: '16px', fontSize: '14px' }}>
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit}>
          <div style={{ marginBottom: '16px', position: 'relative' }}>
            <User size={18} color="var(--text-muted)" style={{ position: 'absolute', left: '16px', top: '14px' }} />
            <input 
              type="text" 
              placeholder="Username" 
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              style={{ paddingLeft: '44px', marginBottom: 0 }}
              required 
            />
          </div>
          
          <div style={{ marginBottom: '24px', position: 'relative' }}>
            <Lock size={18} color="var(--text-muted)" style={{ position: 'absolute', left: '16px', top: '14px' }} />
            <input 
              type="password" 
              placeholder="Password" 
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              style={{ paddingLeft: '44px', marginBottom: 0 }}
              required 
            />
          </div>
          
          <button type="submit" className="btn-primary" style={{ width: '100%' }} disabled={loading}>
            {loading ? 'Authenticating...' : 'Sign In To Portal'}
          </button>
        </form>

        {students.length > 0 && (
          <div style={{ marginTop: '24px', paddingTop: '16px', borderTop: '1px solid var(--glass-border)', textAlign: 'center' }}>
            <p style={{ color: 'var(--text-muted)', fontSize: '12px', marginBottom: '8px' }}>Demo Accounts (Click to fill):</p>
            <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap', justifyContent: 'center' }}>
               {students.map(s => (
                 <span 
                   key={s.id} 
                   style={{ fontSize: '11px', background: 'rgba(255,255,255,0.05)', padding: '4px 8px', borderRadius: '4px', cursor: 'pointer', border: '1px solid var(--glass-border)' }}
                   onClick={() => setUsername(s.username)}
                 >
                   {s.username}
                 </span>
               ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
