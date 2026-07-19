import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Settings, Zap, BookOpen, UserCheck, Search, Lightbulb } from 'lucide-react';

export default function Simulation({ user }) {
  const [attSlider, setAttSlider] = useState(85);
  const [studySlider, setStudySlider] = useState(45);
  const [prediction, setPrediction] = useState(0.5);
  const [llmResult, setLlmResult] = useState('');
  const [generating, setGenerating] = useState(false);
  
  // Baseline prediction (no overrides)
  useEffect(() => {
    runSimulation(null, null);
  }, [user.id]);
  
  // Dynamic prediction on slider change
  useEffect(() => {
    // Debounce or just call it directly since locally hosted
    const timeout = setTimeout(() => {
      runSimulation(attSlider, studySlider);
    }, 300);
    return () => clearTimeout(timeout);
  }, [attSlider, studySlider, user.id]);

  const runSimulation = async (att, study) => {
    try {
      const payload = {};
      if (att !== null) payload.attendance = att;
      if (study !== null) payload.study_time = study;
      
      const res = await axios.post(`http://localhost:5000/api/student/${user.id}/simulate`, payload);
      setPrediction(res.data.prediction);
    } catch (err) {
      console.error("Simulation failed");
    }
  };

  const explainWeaknesses = async () => {
    setGenerating(true);
    setLlmResult('');
    try {
      const res = await axios.get(`http://localhost:5000/api/student/${user.id}/recommendation`);
      setLlmResult(res.data.explanation);
    } catch (err) {
      setLlmResult('Error generating AI explanation. Ensure the backend has a valid Gemini API Key configured or mock active.');
    } finally {
      setGenerating(false);
    }
  };

  const predPercentage = Math.round(prediction * 100);

  return (
    <div className="animate-fade-in" style={{ display: 'flex', flexDirection: 'column', gap: '32px' }}>
      <div>
        <h1 className="gradient-text">AI Digital Twin Simulator</h1>
        <p style={{ color: 'var(--text-muted)' }}>See how changing your habits dynamically affects your Deep Knowledge Tracing outcomes.</p>
      </div>

      <div className="grid-2">
        <div className="glass-panel">
          <h2 style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '24px' }}>
            <Settings size={24} color="#3b82f6" />
            Adjust "What-If" Variables
          </h2>
          
          <div style={{ marginBottom: '32px' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '12px' }}>
              <strong style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <UserCheck size={18} color="var(--text-muted)"/> Target Daily Attendance
              </strong>
              <span>{attSlider}%</span>
            </div>
            <input 
              type="range" 
              className="slider" 
              min="0" max="100" 
              value={attSlider} 
              onChange={e => setAttSlider(parseInt(e.target.value))} 
              style={{ width: '100%', accentColor: 'var(--accent-primary)' }}
            />
            <p style={{ fontSize: '12px', color: 'var(--text-muted)', marginTop: '8px' }}>Simulate attending {attSlider}% of lessons for the next 2 weeks.</p>
          </div>

          <div>
            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '12px' }}>
              <strong style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <BookOpen size={18} color="var(--text-muted)"/> Target Study Habit
              </strong>
              <span>{studySlider} mins/day</span>
            </div>
            <input 
              type="range" 
              className="slider" 
              min="0" max="120" step="5"
              value={studySlider} 
              onChange={e => setStudySlider(parseInt(e.target.value))} 
              style={{ width: '100%', accentColor: '#8b5cf6' }}
            />
            <p style={{ fontSize: '12px', color: 'var(--text-muted)', marginTop: '8px' }}>Simulate maintaining {studySlider} mins of active studying daily.</p>
          </div>
        </div>

        <div className="glass-panel" style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center' }}>
          <h2 style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '8px' }}>
            <Target size={24} color="var(--success)" />
            Predicted Next-Subject Pass Rate
          </h2>
          <p style={{ color: 'var(--text-muted)', marginBottom: '32px', textAlign: 'center' }}>
            Live prediction from the backend Knowledge Tracing Model.
          </p>

          <div style={{
            position: 'relative', width: '200px', height: '200px', 
            borderRadius: '50%', background: `conic-gradient(var(--accent-primary) ${predPercentage}%, rgba(255,255,255,0.05) ${predPercentage}%)`,
            display: 'flex', alignItems: 'center', justifyContent: 'center'
          }}>
            <div style={{
              width: '180px', height: '180px', borderRadius: '50%', background: 'var(--bg-dark)',
              display: 'flex', alignItems: 'center', justifyContent: 'center', flexDirection: 'column'
            }}>
              <span style={{ fontSize: '48px', fontWeight: 'bold', color: predPercentage > 60 ? 'var(--text-light)' : 'var(--danger)' }}>
                {predPercentage}%
              </span>
              <span style={{ fontSize: '12px', color: 'var(--text-muted)' }}>Chance to Pass</span>
            </div>
          </div>
        </div>
      </div>

      <div className="glass-panel">
        <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', marginBottom: '24px' }}>
          <div>
            <h2 style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '8px' }}>
              <Lightbulb size={24} color="#f59e0b" />
              AI Learning Diagnosis & Explainable Weaknesses
            </h2>
            <p style={{ color: 'var(--text-muted)' }}>Use LLM capabilities to synthesize an actionable recommendation utilizing standard metrics.</p>
          </div>
          <button className="btn-primary" onClick={explainWeaknesses} disabled={generating}>
            {generating ? 'Analyzing...' : 'Generate Plan'}
          </button>
        </div>

        {llmResult && (
          <div style={{ padding: '24px', background: 'rgba(255,255,255,0.02)', borderRadius: '12px', border: '1px solid var(--glass-border)' }}>
            <pre style={{ whiteSpace: 'pre-wrap', fontFamily: 'inherit', lineHeight: '1.6' }}>
              {llmResult.split('\n').map((line, idx) => {
                if(line.startsWith('**') || line.startsWith('#')) {
                  return <strong key={idx} style={{ display: 'block', color: 'var(--accent-primary)', marginTop: '8px' }}>{line}</strong>
                }
                return <span key={idx} style={{ display: 'block', marginBottom: '4px' }}>{line}</span>
              })}
            </pre>
          </div>
        )}
      </div>
    </div>
  );
}
