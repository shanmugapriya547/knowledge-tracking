import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip as RechartsTooltip, ResponsiveContainer, BarChart, Bar } from 'recharts';
import { Target, Activity, CheckCircle, AlertOctagon } from 'lucide-react';

export default function Dashboard({ user }) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // Fetch dashboard stats from backend
    axios.get(`http://localhost:5000/api/student/${user.id}/dashboard`)
      .then(res => {
        setData(res.data);
        setLoading(false);
      })
      .catch(err => {
        console.error("Failed to load generic student dashboard");
        setLoading(false);
      });
  }, [user.id]);

  if (loading) return <div className="animate-fade-in"><h2 className="gradient-text">Loading insights...</h2></div>;

  if (!data || data.error) return (
    <div className="glass-panel" style={{ textAlign: 'center', padding: '100px 0' }}>
      <AlertOctagon size={48} color="var(--danger)" style={{ marginBottom: '16px' }} />
      <h2>No Historical Data Found</h2>
      <p style={{ color: 'var(--text-muted)' }}>This profile hasn't logged enough interactive sessions for tracking.</p>
    </div>
  );

  const { stats, population, history } = data;

  // Compute a rolling average for the line chart
  const validHistory = history.map((h, i) => {
    // Calculate simple rolling accuracy over last 5
    const windowStart = Math.max(0, i - 4);
    const windowSlice = history.slice(windowStart, i + 1);
    const rollingAvg = windowSlice.reduce((sum, item) => sum + item.correct, 0) / windowSlice.length * 100;
    
    return {
      index: i + 1,
      name: h.skill_name || `Topic ${h.skill_id}`,
      accuracy: Math.round(rollingAvg),
      study_time: h.study_time_mins,
      difficulty: h.difficulty
    };
  });

  return (
    <div className="animate-fade-in" style={{ display: 'flex', flexDirection: 'column', gap: '32px' }}>
      <div>
        <h1 className="gradient-text">Performance Dashboard</h1>
        <p style={{ color: 'var(--text-muted)' }}>Real-time analytics and predictive insights.</p>
      </div>

      {stats.is_at_risk && (
        <div className="glass-panel" style={{ background: 'rgba(239, 68, 68, 0.1)', border: '1px solid var(--danger)', display: 'flex', alignItems: 'center', gap: '16px' }}>
          <AlertOctagon color="var(--danger)" size={32} />
          <div>
            <h3 style={{ color: 'var(--danger)', marginBottom: '4px' }}>Attention Required</h3>
            <p>Your recent score drops and slipping attendance patterns categorize you as "At Risk". Please view the Digital Twin to see how you can course correct.</p>
          </div>
        </div>
      )}

      <div className="grid-4">
        <div className="glass-panel">
          <p style={{ color: 'var(--text-muted)', fontSize: '14px', marginBottom: '8px', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Target size={16} /> Average Score
          </p>
          <div style={{ display: 'flex', alignItems: 'baseline', gap: '8px' }}>
            <h2 style={{ fontSize: '28px' }}>{stats.avg_score?.toFixed(1)}%</h2>
            <span style={{ fontSize: '14px', color: (stats.avg_score > population.avg_score) ? 'var(--success)' : 'var(--danger)' }}>
              {stats.avg_score > population.avg_score ? '↑' : '↓'} {(Math.abs(stats.avg_score - population.avg_score)).toFixed(1)}% vs Pop
            </span>
          </div>
        </div>
        
        <div className="glass-panel">
          <p style={{ color: 'var(--text-muted)', fontSize: '14px', marginBottom: '8px', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Activity size={16} /> Attendance Rate
          </p>
          <div style={{ display: 'flex', alignItems: 'baseline', gap: '8px' }}>
            <h2 style={{ fontSize: '28px' }}>{stats.avg_attendance?.toFixed(1)}%</h2>
            <span style={{ fontSize: '14px', color: (stats.avg_attendance > population.avg_attendance) ? 'var(--success)' : 'var(--danger)' }}>
              vs {population.avg_attendance?.toFixed(1)}% Avg
            </span>
          </div>
        </div>
        
        <div className="glass-panel">
          <p style={{ color: 'var(--text-muted)', fontSize: '14px', marginBottom: '8px', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <CheckCircle size={16} /> Total Hours Logged
          </p>
          <h2 style={{ fontSize: '28px' }}>{stats.total_study_time?.toFixed(1)}h</h2>
        </div>
        
        <div className="glass-panel">
          <p style={{ color: 'var(--text-muted)', fontSize: '14px', marginBottom: '8px', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <AlertOctagon size={16} /> Weakest Topic
          </p>
          <h2 style={{ fontSize: '22px', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
            {stats.weakest_skills?.[0]?.skill_name || 'N/A'}
          </h2>
        </div>
      </div>

      <div className="grid-2">
        <div className="glass-panel" style={{ height: '400px' }}>
          <h3 style={{ marginBottom: '24px' }}>Learning Progression (Last 20 Sessions)</h3>
          <ResponsiveContainer width="100%" height="90%">
            <LineChart data={validHistory}>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.1)" />
              <XAxis dataKey="index" stroke="var(--text-muted)" tick={{ fill: 'var(--text-muted)' }} />
              <YAxis domain={[0, 100]} stroke="var(--text-muted)" tick={{ fill: 'var(--text-muted)' }} />
              <RechartsTooltip 
                contentStyle={{ background: 'var(--bg-dark)', border: '1px solid var(--glass-border)', borderRadius: '8px' }} 
              />
              <Line type="monotone" dataKey="accuracy" name="Rolling Acc (%)" stroke="url(#colorUv)" strokeWidth={3} dot={{ r: 4, fill: "var(--bg-dark)", strokeWidth: 2 }} activeDot={{ r: 6 }} />
              <defs>
                <linearGradient id="colorUv" x1="0" y1="0" x2="1" y2="0">
                  <stop offset="5%" stopColor="#3b82f6" stopOpacity={1}/>
                  <stop offset="95%" stopColor="#8b5cf6" stopOpacity={1}/>
                </linearGradient>
              </defs>
            </LineChart>
          </ResponsiveContainer>
        </div>

        <div className="glass-panel" style={{ height: '400px' }}>
          <h3 style={{ marginBottom: '24px' }}>Performance vs Attendance Impact</h3>
          {stats.score_when_high_attendance && stats.score_when_low_attendance ? (
            <ResponsiveContainer width="100%" height="90%">
              <BarChart data={[
                { name: 'High Attendance Returns (>75%)', score: stats.score_when_high_attendance },
                { name: 'Low Attendance Returns (<75%)', score: stats.score_when_low_attendance },
              ]} margin={{ top: 20 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.1)" vertical={false} />
                <XAxis dataKey="name" stroke="var(--text-muted)" tick={{ fill: 'var(--text-muted)' }} />
                <YAxis domain={[0, 100]} stroke="var(--text-muted)" />
                <RechartsTooltip contentStyle={{ background: 'var(--bg-dark)', border: '1px solid var(--glass-border)', borderRadius: '8px' }} cursor={{fill: 'rgba(255,255,255,0.05)'}} />
                <Bar dataKey="score" radius={[4, 4, 0, 0]}>
                  {
                    [0, 1].map((entry, index) => (
                      <cell key={`cell-${index}`} fill={index === 0 ? "var(--success)" : "var(--danger)"} />
                    ))
                  }
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div style={{ display: 'flex', height: '100%', alignItems: 'center', justifyContent: 'center', color: 'var(--text-muted)' }}>
              Need more variance in attendance data to display correlation.
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
