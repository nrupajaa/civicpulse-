import React, { useState, useEffect } from 'react';
import { FileText, Zap, Smile } from 'lucide-react';
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts';
import Leaderboard from './Leaderboard';

const Dashboard = ({ data }) => {
  const [timelineData, setTimelineData] = useState([]);

  useEffect(() => {
    const fetchTimeline = async () => {
      try {
        const response = await fetch('http://localhost:5000/api/analytics/timeline');
        const json = await response.json();
        setTimelineData(json);
      } catch (err) {
        console.error('Error fetching timeline data', err);
      }
    };
    fetchTimeline();
    const interval = setInterval(fetchTimeline, 60000);
    return () => clearInterval(interval);
  }, []);

  const surges = data.filter(p => p.surge);
  const totalSignatures = data.reduce((acc, curr) => acc + curr.current_signatures, 0);
  
  // Calculate a fake overall sentiment score based on data for UI
  const posCount = data.filter(p => p.sentiment === 'Positive').length;
  const sentimentScore = data.length > 0 ? Math.round((posCount / data.length) * 100) : 0;

  return (
    <div>
      <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '2rem'}}>
        <div>
          <h1 style={{fontSize: '40px', letterSpacing: '-1px'}}>Strategic Overview</h1>
          <p style={{color: 'var(--text-secondary)'}}>Real-time legislative velocity and public sentiment analysis.</p>
        </div>
        <div style={{background: 'var(--surface-container-low)', padding: '10px 16px', borderRadius: 'var(--radius-sm)', border: '1px solid rgba(255,255,255,0.05)', fontSize: '12px', display: 'flex', alignItems: 'center', gap: '10px'}}>
          <span className="analytical-label">Timeframe:</span>
          <span style={{color: 'var(--accent-cyan)', fontWeight: 'bold'}}>Last 30 Days ▼</span>
        </div>
      </div>

      <div className="metrics-grid">
        <div className="glass-card">
          <div style={{display: 'flex', justifyContent: 'space-between', marginBottom: '1rem'}}>
            <div style={{background: 'rgba(0, 242, 255, 0.1)', padding: '8px', borderRadius: 'var(--radius-sm)'}}>
              <FileText size={20} color="var(--accent-cyan)" />
            </div>
            <div style={{color: 'var(--accent-green)', fontSize: '12px', fontWeight: 'bold'}}>~ +12.4%</div>
          </div>
          <div className="analytical-label" style={{marginBottom: '0.5rem'}}>Total Petitions</div>
          <div className="metric-value tabular-data">{data.length.toLocaleString()}</div>
          <div className="neon-progress-track">
            <div className="neon-progress-fill" style={{width: '65%'}}></div>
          </div>
        </div>

        <div className="glass-card">
          <div style={{display: 'flex', justifyContent: 'space-between', marginBottom: '1rem'}}>
            <div style={{background: 'rgba(188, 19, 254, 0.1)', padding: '8px', borderRadius: 'var(--radius-sm)'}}>
              <Zap size={20} color="var(--accent-purple)" />
            </div>
            <div style={{color: '#ffb4ab', fontSize: '12px', fontWeight: 'bold'}}>⚠ High Risk</div>
          </div>
          <div className="analytical-label" style={{marginBottom: '0.5rem'}}>Active Surges</div>
          <div className="metric-value tabular-data">{surges.length}</div>
          <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: '0.5rem'}}>
            <span className="analytical-label" style={{fontSize: '10px'}}>Momentum Gauge</span>
          </div>
          <div className="neon-progress-track">
            <div className="neon-progress-fill purple" style={{width: `${Math.min((surges.length / 10) * 100, 100)}%`}}></div>
          </div>
        </div>

        <div className="glass-card">
          <div style={{display: 'flex', justifyContent: 'space-between', marginBottom: '1rem'}}>
            <div style={{background: 'rgba(255, 255, 255, 0.05)', padding: '8px', borderRadius: 'var(--radius-sm)'}}>
              <Smile size={20} color="var(--text-secondary)" />
            </div>
            <div style={{color: 'var(--text-secondary)', fontSize: '12px'}}>Updated Just Now</div>
          </div>
          <div className="analytical-label" style={{marginBottom: '0.5rem'}}>Civic Sentiment</div>
          <div className="metric-value tabular-data">{sentimentScore}%</div>
          <div style={{display: 'flex', alignItems: 'center', gap: '10px', marginTop: '0.5rem'}}>
            <span style={{color: 'var(--accent-cyan)', fontSize: '12px', fontWeight: 'bold'}}>+1.2k</span>
            <span className="analytical-label" style={{fontSize: '10px'}}>Positive Shift</span>
          </div>
        </div>
      </div>

      <div className="glass-card" style={{marginTop: '2rem'}}>
        <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '2rem'}}>
          <div>
            <h2 style={{margin: 0}}>Momentum Analytics</h2>
            <p style={{color: 'var(--text-secondary)', fontSize: '14px'}}>New signatures gained per hour vs. petitions crossing surge threshold</p>
          </div>
          <div style={{display: 'flex', gap: '20px'}}>
            <div style={{display: 'flex', alignItems: 'center', gap: '8px'}}>
              <div style={{width: '10px', height: '10px', borderRadius: '50%', background: 'var(--accent-cyan)', boxShadow: 'var(--shadow-glow-cyan)'}}></div>
              <span className="analytical-label">Total Signatures</span>
            </div>
            <div style={{display: 'flex', alignItems: 'center', gap: '8px'}}>
              <div style={{width: '10px', height: '10px', borderRadius: '50%', background: 'var(--accent-purple)', boxShadow: 'var(--shadow-glow-purple)'}}></div>
              <span className="analytical-label">Surge Events</span>
            </div>
          </div>
        </div>
        
        <div style={{height: '250px', position: 'relative'}}>
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={timelineData} margin={{ top: 10, right: 10, left: 0, bottom: 0 }}>
              <XAxis dataKey="time" stroke="var(--text-secondary)" fontSize={12} tickMargin={10} axisLine={false} tickLine={false} />
              <YAxis yAxisId="left" stroke="var(--text-secondary)" fontSize={12} axisLine={false} tickLine={false} tickFormatter={(val) => val >= 1000 ? (val / 1000).toFixed(1) + 'k' : val} />
              <YAxis yAxisId="right" orientation="right" stroke="var(--text-secondary)" fontSize={12} axisLine={false} tickLine={false} />
              <Tooltip 
                contentStyle={{ background: 'rgba(0, 0, 0, 0.8)', border: '1px solid rgba(255,255,255,0.1)', borderRadius: 'var(--radius-sm)' }}
                itemStyle={{ fontSize: '12px', fontWeight: 'bold' }}
                labelStyle={{ color: 'var(--text-secondary)', fontSize: '10px', marginBottom: '5px' }}
              />
              <Line yAxisId="left" type="monotone" dataKey="total_signatures" name="Signatures" stroke="var(--accent-cyan)" strokeWidth={3} dot={false} style={{filter: 'drop-shadow(0 0 8px rgba(0,242,255,0.5))'}} />
              <Line yAxisId="right" type="monotone" dataKey="surge_count" name="Surges" stroke="var(--accent-purple)" strokeWidth={3} dot={false} style={{filter: 'drop-shadow(0 0 8px rgba(188,19,254,0.5))'}} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div style={{marginTop: '2rem'}}>
        <Leaderboard data={data} />
      </div>
    </div>
  );
};

export default Dashboard;
