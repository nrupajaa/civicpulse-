
import { useState, useEffect, useCallback } from 'react';
import axios from 'axios';
import { Users, MapPin, Calendar, ExternalLink } from 'lucide-react';

const API = 'http://127.0.0.1:5000/api';

// The backend stores UTC like "2026-11-20 12:30:00"; show it in the viewer's local time
const parseUtc = (ts) => new Date(ts.replace(' ', 'T') + 'Z');
const formatWhen = (ts) =>
  parseUtc(ts).toLocaleString([], { weekday: 'short', day: 'numeric', month: 'short', hour: 'numeric', minute: '2-digit' });
const toLocalInput = (d) => {
  const pad = (n) => String(n).padStart(2, '0');
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`;
};

const EMPTY_FORM = { petition_id: '', title: '', location: '', starts_local: '', orig_local: '', description: '' };

const inputStyle = {
  width: '100%', boxSizing: 'border-box', padding: '9px 10px', background: '#0d0d12', color: '#FFF',
  border: '1px solid rgba(255,255,255,0.15)', borderRadius: '8px', fontSize: '13px', fontFamily: 'inherit',
};
const primaryBtn = {
  background: 'var(--accent-cyan)', color: '#000', border: 'none', borderRadius: '8px',
  padding: '9px 16px', fontSize: '13px', fontWeight: 700, cursor: 'pointer',
};
const outlineBtn = {
  background: 'transparent', color: 'var(--accent-cyan)', border: '1px solid rgba(255,255,255,0.2)',
  borderRadius: '8px', padding: '8px 14px', fontSize: '12px', cursor: 'pointer',
};
const metaRow = { display: 'flex', alignItems: 'center', gap: '8px', color: 'var(--text-secondary)', fontSize: '13px' };

export default function SigningParties({ username, petitions = [] }) {
  const [tab, setTab] = useState('upcoming');
  const [parties, setParties] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [showForm, setShowForm] = useState(false);
  const [editingId, setEditingId] = useState(null);
  const [form, setForm] = useState(EMPTY_FORM);
  const [query, setQuery] = useState('');
  const [saving, setSaving] = useState(false);

  const load = useCallback(async () => {
    if (!username) return;
    try {
      const res = await axios.get(`${API}/parties`, { params: { username, mine: tab === 'mine' ? 1 : 0 } });
      setParties(res.data);
    } catch (err) {
      console.error('Could not load signing parties:', err);
    } finally {
      setLoading(false);
    }
  }, [username, tab]);

  useEffect(() => {
    setLoading(true);
    load();
    const id = setInterval(load, 20000);
    return () => clearInterval(id);
  }, [load]);

  const setField = (key) => (e) => setForm((f) => ({ ...f, [key]: e.target.value }));

  const openCreate = () => {
    setEditingId(null);
    setForm(EMPTY_FORM);
    setQuery('');
    setError('');
    setShowForm(true);
  };

  const openEdit = (p) => {
    const local = toLocalInput(parseUtc(p.starts_at));
    setEditingId(p.id);
    setForm({ petition_id: p.petition_id, title: p.title, location: p.location, starts_local: local, orig_local: local, description: p.description });
    setError('');
    setShowForm(true);
  };

  const closeForm = () => {
    setShowForm(false);
    setEditingId(null);
    setForm(EMPTY_FORM);
  };

  const save = async () => {
    setError('');
    const editing = editingId !== null;
    if (!editing && !form.petition_id) return setError('Choose the petition you will sign.');
    if (!form.title.trim() || !form.location.trim()) return setError('Title and location are required.');
    const startsAt = new Date(form.starts_local);
    if (isNaN(startsAt.getTime())) return setError('Choose a date and time.');
    setSaving(true);
    try {
      if (!editing) {
        await axios.post(`${API}/parties`, {
          username, petition_id: form.petition_id, title: form.title, description: form.description,
          location: form.location, starts_at: startsAt.toISOString(),
        });
      } else {
        const changes = { username, title: form.title, description: form.description, location: form.location };
        if (form.starts_local !== form.orig_local) changes.starts_at = startsAt.toISOString();
        await axios.put(`${API}/parties/${editingId}`, changes);
      }
      closeForm();
      await load();
    } catch (err) {
      setError(err.response?.data?.error || 'Could not save. Is the backend running?');
    } finally {
      setSaving(false);
    }
  };

  // Join / leave update the screen immediately, then confirm with the server
  const setJoined = async (party, join) => {
    setError('');
    setParties((prev) => {
      if (!join && tab === 'mine') return prev.filter((p) => p.id !== party.id);
      return prev.map((p) =>
        p.id === party.id ? { ...p, joined: join, participant_count: p.participant_count + (join ? 1 : -1) } : p
      );
    });
    try {
      await axios.post(`${API}/parties/${party.id}/${join ? 'join' : 'leave'}`, { username });
    } catch (err) {
      setError(err.response?.data?.error || 'Could not update. Please try again.');
    }
    load();
  };

  const cancelParty = async (party) => {
    if (!window.confirm('Cancel this signing party? Participants will be notified.')) return;
    setParties((prev) => prev.filter((p) => p.id !== party.id));
    try {
      await axios.post(`${API}/parties/${party.id}/cancel`, { username });
    } catch (err) {
      setError(err.response?.data?.error || 'Could not cancel. Please try again.');
      load();
    }
  };

  const q = query.trim().toLowerCase();
  const options = petitions.filter((p) => !q || (p.title || '').toLowerCase().includes(q)).slice(0, 50);
  if (form.petition_id && !options.some((p) => p.id === form.petition_id)) {
    const selected = petitions.find((p) => p.id === form.petition_id);
    if (selected) options.unshift(selected);
  }

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '1.5rem', gap: '16px' }}>
        <div>
          <h1 style={{ fontSize: '32px', letterSpacing: '-1px', margin: 0 }}>Signing Parties</h1>
          <p style={{ color: 'var(--text-secondary)', marginTop: '6px' }}>
            Meet other supporters and sign a petition together.
          </p>
        </div>
        <button style={primaryBtn} onClick={openCreate}>+ Host a signing party</button>
      </div>

      {showForm && (
        <div className="glass-card" style={{ padding: '1.25rem', marginBottom: '1.5rem', display: 'flex', flexDirection: 'column', gap: '12px' }}>
          <div style={{ color: '#FFF', fontWeight: 700 }}>{editingId === null ? 'Host a signing party' : 'Edit signing party'}</div>

          {editingId === null && (
            <div>
              <div className="analytical-label" style={{ marginBottom: '6px' }}>Petition to sign</div>
              <input style={{ ...inputStyle, marginBottom: '8px' }} placeholder="Search petitions…" value={query} onChange={(e) => setQuery(e.target.value)} />
              <select style={inputStyle} value={form.petition_id} onChange={setField('petition_id')}>
                <option value="">Choose a petition…</option>
                {options.map((p) => (
                  <option key={p.id} value={p.id}>{p.title}</option>
                ))}
              </select>
            </div>
          )}

          <div>
            <div className="analytical-label" style={{ marginBottom: '6px' }}>Event title</div>
            <input style={inputStyle} maxLength={120} placeholder="e.g. Sign for the lake at Cubbon Park" value={form.title} onChange={setField('title')} />
          </div>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
            <div>
              <div className="analytical-label" style={{ marginBottom: '6px' }}>Date and time</div>
              <input type="datetime-local" style={inputStyle} min={toLocalInput(new Date())} value={form.starts_local} onChange={setField('starts_local')} />
            </div>
            <div>
              <div className="analytical-label" style={{ marginBottom: '6px' }}>Meeting location</div>
              <input style={inputStyle} maxLength={200} placeholder="Place, landmark or address" value={form.location} onChange={setField('location')} />
            </div>
          </div>
          <div>
            <div className="analytical-label" style={{ marginBottom: '6px' }}>Details (optional)</div>
            <textarea style={{ ...inputStyle, minHeight: '70px', resize: 'vertical' }} maxLength={1000} placeholder="What to bring, who to look for, how long it will take…" value={form.description} onChange={setField('description')} />
          </div>

          {error && <div style={{ color: '#FF6B6B', fontSize: '13px' }}>{error}</div>}
          <div style={{ display: 'flex', gap: '10px' }}>
            <button style={{ ...primaryBtn, opacity: saving ? 0.6 : 1 }} disabled={saving} onClick={save}>
              {saving ? 'Saving…' : editingId === null ? 'Create party' : 'Save changes'}
            </button>
            <button style={outlineBtn} onClick={closeForm}>Close</button>
          </div>
        </div>
      )}

      <div style={{ display: 'flex', gap: '8px', marginBottom: '1rem' }}>
        {[['upcoming', 'Upcoming'], ['mine', 'My parties']].map(([key, name]) => (
          <button
            key={key}
            onClick={() => setTab(key)}
            style={{
              ...outlineBtn,
              background: tab === key ? 'rgba(0,209,255,0.12)' : 'transparent',
              color: tab === key ? 'var(--accent-cyan)' : 'var(--text-secondary)',
            }}
          >
            {name}
          </button>
        ))}
      </div>

      {error && !showForm && <div style={{ color: '#FF6B6B', fontSize: '13px', marginBottom: '1rem' }}>{error}</div>}

      {loading && <div style={{ color: 'var(--text-secondary)' }}>Loading…</div>}
      {!loading && parties.length === 0 && (
        <div className="glass-card" style={{ padding: '2rem', textAlign: 'center', color: 'var(--text-secondary)' }}>
          {tab === 'mine'
            ? 'You haven’t joined any signing parties yet. Check the Upcoming tab, or host your own.'
            : 'No upcoming signing parties yet. Be the first to host one.'}
        </div>
      )}

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(330px, 1fr))', gap: '16px' }}>
        {parties.map((p) => (
          <div key={p.id} className="glass-card" style={{ padding: '1.25rem', display: 'flex', flexDirection: 'column', gap: '10px' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', gap: '12px' }}>
              <h3 style={{ color: '#FFF', fontSize: '17px', margin: 0 }}>{p.title}</h3>
              {p.is_organizer && <span className="badge badge-category">Hosting</span>}
              {!p.is_organizer && p.joined && <span className="badge badge-category">Going</span>}
            </div>
            <div style={{ color: 'var(--text-secondary)', fontSize: '13px' }}>
              To sign:{' '}
              <a href={p.petition_url} target="_blank" rel="noreferrer" style={{ color: 'var(--accent-cyan)' }}>
                {p.petition_title}
              </a>
            </div>
            <div style={metaRow}><Calendar size={14} /> {formatWhen(p.starts_at)}</div>
            <div style={metaRow}><MapPin size={14} /> {p.location}</div>
            <div style={metaRow}>
              <Users size={14} /> {p.participant_count} {p.participant_count === 1 ? 'person' : 'people'} going · hosted by {p.organizer}
            </div>
            {p.description && <div style={{ color: '#CFCFD6', fontSize: '13px' }}>{p.description}</div>}

            <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap', marginTop: '4px' }}>
              {p.is_organizer ? (
                <>
                  <button style={outlineBtn} onClick={() => openEdit(p)}>Edit</button>
                  <button style={{ ...outlineBtn, color: '#FF6B6B' }} onClick={() => cancelParty(p)}>Cancel party</button>
                </>
              ) : p.joined ? (
                <button style={outlineBtn} onClick={() => setJoined(p, false)}>Leave</button>
              ) : (
                <button style={primaryBtn} onClick={() => setJoined(p, true)}>Join</button>
              )}
              <a href={p.petition_url} target="_blank" rel="noreferrer" style={{ ...outlineBtn, textDecoration: 'none', display: 'inline-flex', alignItems: 'center', gap: '6px' }}>
                Open petition <ExternalLink size={12} />
              </a>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
