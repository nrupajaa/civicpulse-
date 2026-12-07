
import { useState, useEffect, useRef, useCallback } from 'react';
import axios from 'axios';
import { Bell } from 'lucide-react';

const API = 'http://127.0.0.1:5000/api';
const ICONS = { milestone: '🏁', trending: '🔥', activity: '📣', test: '🔔' };

function timeAgo(ts) {
  const d = new Date(ts.replace(' ', 'T') + 'Z');
  const s = Math.floor((Date.now() - d.getTime()) / 1000);
  if (s < 60) return 'just now';
  if (s < 3600) return `${Math.floor(s / 60)}m ago`;
  if (s < 86400) return `${Math.floor(s / 3600)}h ago`;
  return `${Math.floor(s / 86400)}d ago`;
}

export default function NotificationBell({ username }) {
  const [open, setOpen] = useState(false);
  const [items, setItems] = useState([]);
  const [unread, setUnread] = useState(0);
  const [settings, setSettings] = useState({ enabled: true });
  const wrapperRef = useRef(null);

  const load = useCallback(async () => {
    try {
      const res = await axios.get(`${API}/notifications`, { params: { username } });
      setItems(res.data.items);
      setUnread(res.data.unread);
    } catch (err) {
      console.error('Notification fetch error:', err);
    }
  }, [username]);

  const loadSettings = useCallback(async () => {
    try {
      const res = await axios.get(`${API}/notifications/settings`, { params: { username } });
      setSettings(res.data);
    } catch (err) {
      console.error('Settings fetch error:', err);
    }
  }, [username]);

  useEffect(() => {
    load();
    loadSettings();
    const id = setInterval(load, 15000);
    return () => clearInterval(id);
  }, [load, loadSettings]);

  useEffect(() => {
    const onClick = (e) => {
      if (wrapperRef.current && !wrapperRef.current.contains(e.target)) setOpen(false);
    };
    document.addEventListener('mousedown', onClick);
    return () => document.removeEventListener('mousedown', onClick);
  }, []);

  const openItem = async (n) => {
    if (!n.is_read) {
      setItems(prev => prev.map(x => (x.id === n.id ? { ...x, is_read: true } : x)));
      setUnread(u => Math.max(0, u - 1));
      axios.post(`${API}/notifications/read`, { username, id: n.id }).catch(() => {});
    }
    if (n.url) window.open(n.url, '_blank', 'noreferrer');
  };

  const markAllRead = async () => {
    setItems(prev => prev.map(x => ({ ...x, is_read: true })));
    setUnread(0);
    axios.post(`${API}/notifications/read`, { username }).catch(() => {});
  };

  const updateSettings = async (changes) => {
    try {
      const res = await axios.post(`${API}/notifications/settings`, { username, ...changes });
      setSettings(res.data);
    } catch (err) {
      console.error('Could not save notification settings:', err);
    }
  };

  const smallBtn = {
    background: 'transparent',
    border: '1px solid rgba(255,255,255,0.15)',
    color: 'var(--accent-cyan)',
    borderRadius: '6px',
    padding: '4px 10px',
    fontSize: '11px',
    cursor: 'pointer',
  };

  return (
    <div ref={wrapperRef}>
      <button
        onClick={() => setOpen(o => !o)}
        title="Notifications"
        style={{
          position: 'relative',
          width: '36px',
          height: '36px',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          background: 'transparent',
          cursor: 'pointer',
          borderRadius: '8px',
          border: '1px solid rgba(255,255,255,0.12)',
          color: settings.enabled ? '#FFF' : 'var(--text-secondary)',
        }}
      >
        <Bell size={18} />

        {unread > 0 && settings.enabled && (
          <span style={{
            position: 'absolute',
            top: '-6px',
            right: '-6px',
            minWidth: '18px',
            height: '18px',
            padding: '0 4px',
            borderRadius: '9px',
            background: '#FF4D4F',
            color: '#FFF',
            fontSize: '10px',
            fontWeight: 700,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            boxSizing: 'border-box',
          }}>
            {unread > 9 ? '9+' : unread}
          </span>
        )}
      </button>

      {open && (
        <div style={{
          position: 'fixed',
          top: '16px',
          left: '300px',
          width: '380px',
          maxHeight: 'calc(100vh - 32px)',
          display: 'flex',
          flexDirection: 'column',
          overflow: 'hidden',
          zIndex: 3000,
          background: '#15151c',
          border: '1px solid rgba(255,255,255,0.12)',
          borderRadius: '12px',
          boxShadow: '0 12px 40px rgba(0,0,0,0.6)',
        }}>

          <div style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            padding: '14px 16px',
            borderBottom: '1px solid rgba(255,255,255,0.08)'
          }}>
            <div style={{ color: '#FFF', fontWeight: 700, fontSize: '15px' }}>
              Notifications {unread > 0 && (
                <span style={{ color: 'var(--accent-cyan)', fontSize: '12px' }}>
                  ({unread} unread)
                </span>
              )}
            </div>

            <button
              onClick={markAllRead}
              disabled={unread === 0}
              style={{ ...smallBtn, opacity: unread === 0 ? 0.4 : 1 }}
            >
              Mark all read
            </button>
          </div>

          <div style={{
            padding: '12px 16px',
            borderBottom: '1px solid rgba(255,255,255,0.08)'
          }}>
            <label style={{
              display: 'flex',
              alignItems: 'center',
              gap: '8px',
              fontSize: '13px',
              color: '#FFF',
              cursor: 'pointer'
            }}>
              <input
                type="checkbox"
                checked={settings.enabled}
                style={{ accentColor: '#00D1FF' }}
                onChange={() => updateSettings({ enabled: !settings.enabled })}
              />
              Enable notifications
            </label>

            {!settings.enabled && (
              <div style={{
                fontSize: '12px',
                color: 'var(--text-secondary)',
                marginTop: '10px'
              }}>
                Notifications are off. You won't receive new ones until you turn them back on.
              </div>
            )}
          </div>

          <div style={{ overflowY: 'auto', flex: 1 }}>
            {items.length === 0 && (
              <div style={{
                padding: '28px 16px',
                textAlign: 'center',
                color: 'var(--text-secondary)',
                fontSize: '13px'
              }}>
                No notifications yet.
              </div>
            )}

            {items.map(n => (
              <div
                key={n.id}
                onClick={() => openItem(n)}
                style={{
                  display: 'flex',
                  gap: '10px',
                  padding: '12px 16px',
                  cursor: 'pointer',
                  borderBottom: '1px solid rgba(255,255,255,0.05)',
                  borderLeft: n.is_read ? '3px solid transparent' : '3px solid var(--accent-cyan)',
                  background: n.is_read ? 'transparent' : 'rgba(0,209,255,0.06)',
                }}
              >
                <div style={{ fontSize: '18px' }}>
                  {ICONS[n.type] || '🔔'}
                </div>

                <div style={{ flex: 1, minWidth: 0 }}>
                  <div style={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    gap: '8px'
                  }}>
                    <span style={{
                      color: '#FFF',
                      fontSize: '13px',
                      fontWeight: n.is_read ? 400 : 700
                    }}>
                      {n.title}
                    </span>

                    <span
                      title={new Date(n.created_at.replace(' ', 'T') + 'Z').toLocaleString()}
                      style={{
                        color: 'var(--text-secondary)',
                        fontSize: '11px',
                        whiteSpace: 'nowrap'
                      }}
                    >
                      {timeAgo(n.created_at)}
                    </span>
                  </div>

                  <div style={{
                    color: 'var(--text-secondary)',
                    fontSize: '12px',
                    marginTop: '2px'
                  }}>
                    {n.message}
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
