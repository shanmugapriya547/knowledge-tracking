import React, { useState } from 'react';
import axios from 'axios';
import { CheckSquare, Calendar, BookOpen } from 'lucide-react';

export default function DataEntry({ user }) {
  const [topic, setTopic] = useState('Algebra Basics');
  const [score, setScore] = useState(1);
  const [difficulty, setDifficulty] = useState(3);
  const [studyTime, setStudyTime] = useState(30);
  const [attendance, setAttendance] = useState(100);
  const [message, setMessage] = useState('');

  const handleScoreSubmit = async (e) => {
    e.preventDefault();
    try {
      await axios.post(`http://localhost:5000/api/student/${user.id}/data`, {
        topic, score, difficulty, study_time: studyTime
      });
      setMessage('Performance record added successfully!');
      setTimeout(() => setMessage(''), 3000);
    } catch {
      setMessage('Failed to add record.');
    }
  };

  const handleAttendanceSubmit = async (e) => {
    e.preventDefault();
    try {
      await axios.post(`http://localhost:5000/api/student/${user.id}/data`, {
        attendance
      });
      setMessage('Attendance updated successfully!');
      setTimeout(() => setMessage(''), 3000);
    } catch {
      setMessage('Failed to update attendance.');
    }
  };

  return (
    <div className="animate-fade-in" style={{ display: 'flex', flexDirection: 'column', gap: '32px' }}>
      <div>
        <h1 className="gradient-text">Data Entry & Sync</h1>
        <p style={{ color: 'var(--text-muted)' }}>Manually input session performance and attendance updates.</p>
      </div>

      {message && (
        <div style={{ background: message.includes('success') ? 'rgba(16, 185, 129, 0.1)' : 'rgba(239, 68, 68, 0.1)', 
                      border: `1px solid ${message.includes('success') ? 'var(--success)' : 'var(--danger)'}`, 
                      color: message.includes('success') ? 'var(--success)' : 'var(--danger)', 
                      padding: '12px', borderRadius: '8px' }}>
          {message}
        </div>
      )}

      <div className="grid-2">
        <div className="glass-panel">
          <h2 style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '24px' }}>
            <BookOpen size={24} color="var(--accent-primary)" />
            Log Quiz/Session Result
          </h2>
          <form onSubmit={handleScoreSubmit}>
            <label style={{ display: 'block', marginBottom: '8px', color: 'var(--text-muted)' }}>Topic</label>
            <select value={topic} onChange={e => setTopic(e.target.value)}>
              <option>Algebra Basics</option>
              <option>Linear Equations</option>
              <option>Geometry: Angles</option>
              <option>Geometry: Triangles</option>
              <option>Trigonometry</option>
              <option>Calculus: Limits</option>
              <option>Calculus: Derivatives</option>
            </select>

            <label style={{ display: 'block', marginBottom: '8px', color: 'var(--text-muted)' }}>Result</label>
            <select value={score} onChange={e => setScore(e.target.value)}>
              <option value={1}>Correct / Passed (1)</option>
              <option value={0}>Incorrect / Failed (0)</option>
            </select>

            <label style={{ display: 'block', marginBottom: '8px', color: 'var(--text-muted)' }}>Difficulty Level (1-5)</label>
            <input type="number" min="1" max="5" value={difficulty} onChange={e => setDifficulty(e.target.value)} />

            <label style={{ display: 'block', marginBottom: '8px', color: 'var(--text-muted)' }}>Study Time (minutes)</label>
            <input type="number" min="0" value={studyTime} onChange={e => setStudyTime(e.target.value)} />

            <button type="submit" className="btn-primary" style={{ width: '100%' }}>Save Quiz Data</button>
          </form>
        </div>

        <div className="glass-panel">
          <h2 style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '24px' }}>
            <Calendar size={24} color="#8b5cf6" />
            Update Daily Attendance
          </h2>
          <form onSubmit={handleAttendanceSubmit}>
            <label style={{ display: 'block', marginBottom: '8px', color: 'var(--text-muted)' }}>Today's Total Check-in Rate (%)</label>
            <input type="number" min="0" max="100" value={attendance} onChange={e => setAttendance(e.target.value)} />
            <button type="submit" className="btn-primary" style={{ width: '100%', background: 'var(--accent-gradient)' }}>Record Attendance</button>
          </form>
          
          <div style={{ marginTop: '24px', padding: '16px', background: 'rgba(255,255,255,0.02)', borderRadius: '8px' }}>
            <p style={{ color: 'var(--text-muted)', fontSize: '14px', lineHeight: '1.5' }}>
              <strong>Note:</strong> Attendance directly feeds into the AI Digital Twin model. High absence streaks dynamically penalty predicted performance across all linked topics.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
