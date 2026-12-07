import React, { useState, useEffect } from 'react';
import { Target, TrendingUp, ShieldAlert, BookOpen } from 'lucide-react';
import { PieChart, Pie, Cell, Tooltip, ResponsiveContainer } from 'recharts';

const AIInsights = ({ insights }) => {
  const [platformData, setPlatformData] = useState([]);
  const [surgeRate, setSurgeRate] = useState({ total_tracked: 0, surging_now: 0 });
  const [milestones, setMilestones] = useState([]);

  const categories = insights?.categories || [
    { name: 'Transit Expansion', value: 45 },
    { name: 'Green Spaces', value: 30 },
    { name: 'Public Safety', value: 25 },
    { name: 'Education Funding', value: 50 }
  ];

  useEffect(() => {
    const fetchInsights = async () => {
      try {
        const [platRes, surgeRes, mileRes] = await Promise.all([
          fetch('http://localhost:5000/api/analytics/platforms'),
          fetch('http://localhost:5000/api/analytics/surgerate'),
          fetch('http://localhost:5000/api/analytics/milestones')
        ]);
        setPlatformData(await platRes.json());
        setSurgeRate(await surgeRes.json());
        setMilestones(await mileRes.json());
      } catch (err) {
        console.error('Error fetching insights data', err);
      }
    };
    fetchInsights();
  }, []);

  return (
    <div>
      <div style={{marginBottom: '2rem'}}>
        <h1 style={{fontSize: '28px', color: '#FFF'}}>Sentiment & Forecasting</h1>
        <p style={{color: 'var(--text-secondary)', fontStyle: 'italic', maxWidth: '800px', marginTop: '0.5rem'}}>
          Real-time analysis of public discourse and civic engagement across all metropolitan vectors.
        </p>
      </div>

      <div style={{display: 'grid', gridTemplateColumns: '1fr 1.5fr', gap: 'var(--layer-gap)', marginBottom: 'var(--layer-gap)'}}>
        {/* Platform Distribution */}
        <div className="glass-card" style={{display: 'flex', flexDirection: 'column'}}>
          <h3 className="analytical-label" style={{marginBottom: '2rem'}}>Platform Distribution</h3>
          <div style={{flex: 1, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center'}}>
            <div style={{width: '200px', height: '200px'}}>
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={platformData}
                    innerRadius={60}
                    outerRadius={80}
                    paddingAngle={5}
                    dataKey="value"
                  >
                    {platformData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={['var(--accent-cyan)', 'var(--accent-purple)', 'var(--accent-green)', '#FFF'][index % 4]} />
                    ))}
                  </Pie>
                  <Tooltip 
                    contentStyle={{ background: 'rgba(0,0,0,0.8)', border: '1px solid rgba(255,255,255,0.1)' }}
                    itemStyle={{ fontSize: '12px' }}
                  />
                </PieChart>
              </ResponsiveContainer>
            </div>
            
            <div style={{display: 'flex', flexWrap: 'wrap', gap: '1rem', marginTop: '1rem', justifyContent: 'center'}}>
              {platformData.map((entry, index) => (
                <div key={index} style={{display: 'flex', alignItems: 'center', gap: '5px'}}>
                  <span style={{width: '8px', height: '8px', borderRadius: '50%', background: ['var(--accent-cyan)', 'var(--accent-purple)', 'var(--accent-green)', '#FFF'][index % 4]}}></span> 
                  <span className="analytical-label">{entry.name} ({entry.value})</span>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Surge Rate */}
        <div className="glass-card">
          <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start'}}>
            <div>
              <h3 className="analytical-label">Surge Rate</h3>
              <p style={{color: 'var(--text-secondary)', fontSize: '14px', marginTop: '5px'}}>Proportion of tracked petitions currently surging.</p>
            </div>
          </div>

          <div style={{display: 'flex', justifyContent: 'center', margin: '3rem 0'}}>
            <div style={{position: 'relative', width: '300px', height: '150px', overflow: 'hidden'}}>
              <div style={{width: '300px', height: '300px', borderRadius: '50%', border: '25px solid rgba(255,255,255,0.05)', borderTopColor: 'var(--accent-cyan)', borderRightColor: 'var(--accent-cyan)', transform: 'rotate(-45deg)', boxShadow: '0 0 20px rgba(0,242,255,0.2)'}}></div>
              <div style={{position: 'absolute', bottom: '0', width: '100%', textAlign: 'center'}}>
                <div className="tabular-data" style={{fontSize: '36px', color: '#FFF'}}>
                  {surgeRate.total_tracked > 0 ? Math.round((surgeRate.surging_now / surgeRate.total_tracked) * 100) : 0}<span style={{fontSize: '18px', color: 'var(--text-secondary)'}}>%</span>
                </div>
                <div className="analytical-label" style={{color: 'var(--accent-cyan)'}}>SURGE RATE</div>
              </div>
            </div>
          </div>

          <div style={{display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '10px'}}>
            <div style={{background: 'rgba(255,255,255,0.03)', padding: '15px', borderRadius: 'var(--radius-sm)'}}>
              <div className="analytical-label" style={{fontSize: '10px', marginBottom: '5px'}}>Surging Now</div>
              <div className="tabular-data" style={{fontSize: '20px'}}>{surgeRate.surging_now}</div>
            </div>
            <div style={{background: 'rgba(255,255,255,0.03)', padding: '15px', borderRadius: 'var(--radius-sm)'}}>
              <div className="analytical-label" style={{fontSize: '10px', marginBottom: '5px'}}>Total Tracked</div>
              <div className="tabular-data" style={{fontSize: '20px'}}>{surgeRate.total_tracked}</div>
            </div>
            <div style={{background: 'rgba(255,255,255,0.03)', padding: '15px', borderRadius: 'var(--radius-sm)'}}>
              <div className="analytical-label" style={{fontSize: '10px', marginBottom: '5px'}}>Last Updated</div>
              <div className="tabular-data" style={{fontSize: '20px'}}>Just now</div>
            </div>
          </div>
        </div>
      </div>

      <div className="glass-card" style={{marginBottom: 'var(--layer-gap)'}}>
        <h3 className="analytical-label" style={{marginBottom: '1.5rem'}}>Key Sentiment Drivers</h3>
        <div style={{display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 'var(--layer-gap)'}}>
          {categories.map((cat, idx) => {
            const icons = [<Target size={20}/>, <TrendingUp size={20}/>, <ShieldAlert size={20}/>, <BookOpen size={20}/>];
            const icon = icons[idx % icons.length];
            const isPurple = idx === 1;
            const colorVar = isPurple ? 'var(--accent-purple)' : 'var(--accent-cyan)';
            
            return (
              <div key={idx} style={{background: 'rgba(255,255,255,0.03)', border: '1px solid rgba(255,255,255,0.05)', padding: '1rem', borderRadius: 'var(--radius-md)', display: 'flex', gap: '15px', alignItems: 'center'}}>
                <div style={{background: `rgba(${isPurple ? '188,19,254' : '0,242,255'}, 0.1)`, color: colorVar, padding: '10px', borderRadius: 'var(--radius-sm)'}}>
                  {icon}
                </div>
                <div style={{flex: 1}}>
                  <div style={{fontWeight: 'bold', fontSize: '14px', marginBottom: '5px'}}>{cat.name}</div>
                  <div style={{display: 'flex', alignItems: 'center', gap: '10px'}}>
                    <span className="analytical-label" style={{fontSize: '9px', color: 'var(--text-secondary)'}}>Impact</span>
                    <div style={{flex: 1, height: '4px', background: 'rgba(255,255,255,0.1)', borderRadius: '2px'}}>
                      <div style={{width: `${Math.min(cat.value + 30, 100)}%`, height: '100%', background: colorVar, borderRadius: '2px'}}></div>
                    </div>
                    <span className="tabular-data" style={{fontSize: '10px', color: colorVar}}>+{Math.round(cat.value / 3.5)}%</span>
                  </div>
                </div>
              </div>
            )
          })}
        </div>
      </div>

      <div className="glass-card">
        <h3 className="analytical-label" style={{marginBottom: '1.5rem'}}>Milestone Proximity — Where Your Signature Matters Most</h3>
        <div style={{display: 'flex', flexDirection: 'column', gap: 'var(--layer-gap)'}}>
          {milestones.map((m, idx) => {
            let color = 'var(--accent-cyan)';
            if (m.progress >= 75) color = 'var(--accent-green)';
            else if (m.progress < 50) color = '#ffb4ab';
            else color = '#ffd700';

            return (
              <div key={idx} style={{background: 'rgba(255,255,255,0.03)', border: '1px solid rgba(255,255,255,0.05)', padding: '1rem', borderRadius: 'var(--radius-md)'}}>
                <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '10px'}}>
                  <a href={m.url} target="_blank" rel="noopener noreferrer" style={{color: '#FFF', fontWeight: 'bold', textDecoration: 'none', fontSize: '14px', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis', maxWidth: '60%'}}>
                    {m.title}
                  </a>
                  <div className="tabular-data" style={{fontSize: '12px', color: 'var(--text-secondary)'}}>
                    {m.current_signatures.toLocaleString()} / {m.target_signatures.toLocaleString()}
                  </div>
                </div>
                <div style={{display: 'flex', alignItems: 'center', gap: '15px'}}>
                  <div style={{flex: 1, height: '6px', background: 'rgba(255,255,255,0.1)', borderRadius: '3px', overflow: 'hidden'}}>
                    <div style={{width: `${m.progress}%`, height: '100%', background: color, borderRadius: '3px', boxShadow: `0 0 10px ${color}`}}></div>
                  </div>
                  <div className="tabular-data" style={{fontSize: '14px', color: color, width: '45px', textAlign: 'right'}}>
                    {m.progress}%
                  </div>
                </div>
              </div>
            )
          })}
        </div>
      </div>
    </div>
  );
};

export default AIInsights;
