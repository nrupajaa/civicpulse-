import React from 'react';
import { Activity, Star } from 'lucide-react';

const Leaderboard = ({ data, follows = [], onToggleFollow }) => {
const topPetitions = [...(data || [])].sort((a, b) => {
  if (b.surge !== a.surge) return (b.surge ? 1 : 0) - (a.surge ? 1 : 0);
  return (Number(b.momentum_score) || 0) - (Number(a.momentum_score) || 0);
}).slice(0, 100);

  return (
    <div>
      <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '2rem'}}>
        <div>
          <h1 className="analytical-label" style={{color: 'var(--accent-purple)', fontSize: '14px', marginBottom: '0.5rem'}}>Live Velocity Matrix</h1>
          <h2 style={{fontSize: '28px', color: '#FFF'}}>Trending <span style={{color: 'var(--accent-cyan)'}}>Petitions</span></h2>
          <p style={{color: 'var(--text-secondary)', maxWidth: '600px', fontSize: '14px'}}>
            Real-time legislative momentum analysis. Track rising civic movements as they gain traction across federal jurisdictions.
          </p>
        </div>

        <div className="glass-card" style={{padding: '12px 20px', display: 'flex', flexDirection: 'column', alignItems: 'flex-end', minWidth: '150px'}}>
          <span className="analytical-label" style={{fontSize: '10px'}}>Global Pulse</span>
          <div style={{display: 'flex', alignItems: 'center', gap: '10px', marginTop: '5px'}}>
            <span className="metric-value tabular-data" style={{fontSize: '24px', color: 'var(--accent-cyan)', margin: 0}}>1.2M+</span>
            <div style={{background: 'rgba(0, 242, 255, 0.1)', padding: '6px', borderRadius: '50%'}}>
              <Activity size={16} color="var(--accent-cyan)" />
            </div>
          </div>
        </div>
      </div>

      <div style={{display: 'grid', gridTemplateColumns: '60px 2fr 1fr 1fr', gap: '20px', padding: '0 20px 10px', borderBottom: '1px solid rgba(255,255,255,0.1)', marginBottom: '1rem'}}>
        <span className="analytical-label">Rank</span>
        <span className="analytical-label">Civic Petition / Motion</span>
        <span className="analytical-label">Total Sigs</span>
        <span className="analytical-label">Momentum</span>
      </div>

      <div className="feed-grid">
        {topPetitions.map((petition, idx) => {
          const isTop = idx === 0;
          const isFollowing = follows.includes(petition.id);

          return (
            <a
              key={idx}
              href={petition.url}
              target="_blank"
              rel="noreferrer"
              style={{textDecoration: 'none', color: 'inherit'}}
            >
              <div className="glass-card" style={{
                display: 'grid',
                gridTemplateColumns: '60px 2fr 1fr 1fr',
                gap: '20px',
                alignItems: 'center',
                borderLeft: isTop ? '3px solid var(--accent-cyan)' : '1px solid transparent',
                padding: '1.25rem',
                cursor: 'pointer'
              }}>
                <div style={{fontSize: '32px', fontWeight: '800', fontStyle: 'italic', color: isTop ? '#FFF' : 'var(--text-secondary)'}}>
                  {String(idx + 1).padStart(2, '0')}
                </div>

                <div>
                  <h3 style={{color: '#FFF', fontSize: '18px', marginBottom: '8px'}}>{petition.title}</h3>

                  <div style={{display: 'flex', alignItems: 'center', gap: '10px'}}>
                    <span className="badge badge-category">{petition.category}</span>
                    <span style={{fontSize: '11px', color: 'var(--text-secondary)'}}>Initiated by: Civic Network</span>

                    {onToggleFollow && (
                      <button
                        onClick={(e) => {
                          e.preventDefault();
                          e.stopPropagation();
                          onToggleFollow(petition.id);
                        }}
                        title={isFollowing ? 'Unfollow this petition' : 'Follow for notifications'}
                        style={{
                          marginLeft: 'auto',
                          background: 'transparent',
                          border: 'none',
                          cursor: 'pointer',
                          display: 'flex',
                          alignItems: 'center',
                          gap: '4px',
                          fontSize: '11px',
                          color: isFollowing ? 'var(--accent-cyan)' : 'var(--text-secondary)'
                        }}
                      >
                        <Star size={14} fill={isFollowing ? 'currentColor' : 'none'} />
                        {isFollowing ? 'Following' : 'Follow'}
                      </button>
                    )}
                  </div>

                  <div style={{display: 'flex', gap: '10px', marginTop: '12px'}}>

                    {/* X BUTTON */}
                    <button
                      type="button"
                      title="Share on X"
                      aria-label="Share on X"
                      onClick={(e) => {
                        e.preventDefault();
                        e.stopPropagation();
                        const text = encodeURIComponent(
                          `${petition.title} ${petition.url || window.location.href}`
                        );
                        window.open(
                          `https://twitter.com/intent/tweet?text=${text}`,
                          '_blank'
                        );
                      }}
                      style={{
                        background: 'transparent',
                        border: '1px solid #FFFFFF',
                        color: '#FFFFFF',
                        padding: '8px',
                        borderRadius: '6px',
                        cursor: 'pointer',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center'
                      }}
                    >
                      <svg viewBox="0 0 24 24" width="15" height="15" fill="currentColor">
                        <path d="M18.9 2H22l-6.8 7.8L23.2 22h-6.3l-5-8.1L4.8 22H1.6l7.3-8.4L1 2h6.5l4.5 7.5L18.9 2zm-1.1 18h1.7L6.4 3.9H4.6L17.8 20z"/>
                      </svg>
                    </button>

                    {/* INSTAGRAM BUTTON */}
                    <button
                      type="button"
                      title="Share on Instagram"
                      aria-label="Share on Instagram"
                      onClick={(e) => {
                        e.preventDefault();
                        e.stopPropagation();

                        const shareText = `${petition.title}\n${petition.url || window.location.href}`;

                        navigator.clipboard.writeText(shareText).then(() => {
                          window.open('https://www.instagram.com/', '_blank');
                          alert('Petition copied! Paste it into your Instagram post or story.');
                        }).catch(() => {
                          alert('Could not copy automatically. Please copy the petition link manually.');
                          window.open('https://www.instagram.com/', '_blank');
                        });
                      }}
                      style={{
                        background: 'transparent',
                        border: '1px solid #E1306C',
                        color: '#E1306C',
                        padding: '8px',
                        borderRadius: '6px',
                        cursor: 'pointer',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center'
                      }}
                    >
                      <svg
                        width="15"
                        height="15"
                        viewBox="0 0 24 24"
                        fill="none"
                        stroke="currentColor"
                        strokeWidth="2.2"
                        strokeLinecap="round"
                        strokeLinejoin="round"
                      >
                        <rect x="3" y="3" width="18" height="18" rx="5"/>
                        <circle cx="12" cy="12" r="4"/>
                        <circle cx="18" cy="6" r="1" fill="currentColor" stroke="none"/>
                      </svg>
                    </button>

                    {/* FACEBOOK BUTTON */}
                    <button
                      type="button"
                      title="Share on Facebook"
                      aria-label="Share on Facebook"
                      onClick={(e) => {
                        e.preventDefault();
                        e.stopPropagation();

                        const shareUrl = encodeURIComponent(
                          petition.url || window.location.href
                        );

                        window.open(
                          `https://www.facebook.com/sharer/sharer.php?u=${shareUrl}`,
                          '_blank'
                        );
                      }}
                      style={{
                        background: 'transparent',
                        border: '1px solid #1877F2',
                        color: '#1877F2',
                        padding: '8px',
                        borderRadius: '6px',
                        cursor: 'pointer',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center'
                      }}
                    >
                      <svg
                        width="15"
                        height="15"
                        viewBox="0 0 24 24"
                        fill="currentColor"
                      >
                        <path d="M24 12.073C24 5.405 18.627 0 12 0S0 5.405 0 12.073C0 18.1 4.388 23.094 10.125 24v-8.437H7.078v-3.49h3.047V9.413c0-3.025 1.792-4.697 4.533-4.697 1.312 0 2.686.236 2.686.236v2.953h-1.513c-1.49 0-1.956.93-1.956 1.885v2.283h3.328l-.532 3.49h-2.796V24C19.612 23.094 24 18.1 24 12.073z"/>
                      </svg>
                    </button>

                  </div>
                </div>

                <div className="tabular-data" style={{fontSize: '20px', color: '#FFF'}}>
                  {(Number(petition.current_signatures) || 0).toLocaleString()}
                </div>

                <div>
                  <svg width="100%" height="40" viewBox="0 0 100 40" preserveAspectRatio="none">
                    <path
                      d={isTop ? "M0,30 Q25,10 50,20 T100,5" : "M0,35 Q30,25 60,30 T100,15"}
                      fill="none"
                      stroke={isTop ? "var(--accent-cyan)" : "var(--accent-purple)"}
                      strokeWidth="2"
                    />
                  </svg>
                </div>
              </div>
            </a>
          );
        })}
      </div>
    </div>
  );
};

export default Leaderboard;