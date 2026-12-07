import { useState, useEffect } from 'react';
import axios from 'axios';
import { Activity, Map as MapIcon, BrainCircuit, Trophy, Flame, LogOut, Users } from 'lucide-react';

import Dashboard from './components/Dashboard';
import MapView from './components/MapView';
import AIInsights from './components/AIInsights';
import Leaderboard from './components/Leaderboard';
import Auth from './components/Auth';
import NotificationBell from './components/NotificationBell';
import SigningParties from './components/SigningParties';
import { useTranslatedData, LANGUAGES } from './useTranslatedData';

function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [user, setUser] = useState(null);
  
  const [page, setPage] = useState('Dashboard');
  const [data, setData] = useState([]);
  const [insights, setInsights] = useState(null);
  const [categories, setCategories] = useState([]);
  const [selectedCategory, setSelectedCategory] = useState('All');
  const [loading, setLoading] = useState(true);
  const [lang, setLang] = useState('en');
  const [follows, setFollows] = useState([]);

  // Must stay above the early returns below (rules of hooks)
  const { translated, translating } = useTranslatedData(data, lang);

  // Check auth on load
  useEffect(() => {
    const token = localStorage.getItem('auth_token');
    const storedUser = localStorage.getItem('auth_user');
    if (token && storedUser) {
      setIsAuthenticated(true);
      setUser(storedUser);
    } else {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    if (!isAuthenticated) return;
    
    setLoading(true);
    const fetchData = async () => {
      try {
        const [petitionsRes, insightsRes] = await Promise.all([
          axios.get('http://127.0.0.1:5000/api/petitions/trending'),
          axios.get('http://127.0.0.1:5000/api/insights')
        ]);
        
        setData(petitionsRes.data);
        setInsights(insightsRes.data);
        
        const uniqueCategories = [...new Set(petitionsRes.data.map(p => p.category))];
        setCategories(["All", ...uniqueCategories]);
      } catch (error) {
        console.error("Error fetching data:", error);
      } finally {
        setLoading(false);
      }
    };
    
    fetchData();
    const interval = setInterval(fetchData, 30000);
    return () => clearInterval(interval);
  }, [isAuthenticated]);

  // Load which petitions this user follows
  useEffect(() => {
    if (!isAuthenticated || !user) return;
    axios.get('http://127.0.0.1:5000/api/follow', { params: { username: user } })
      .then(res => setFollows(res.data))
      .catch(() => {});
  }, [isAuthenticated, user]);

  // Follow / unfollow updates the screen instantly, then tells the server the state we want
  const toggleFollow = (petitionId) => {
    const wasFollowing = follows.includes(petitionId);
    const add = (list) => (list.includes(petitionId) ? list : [...list, petitionId]);
    const remove = (list) => list.filter(id => id !== petitionId);

    setFollows(prev => (wasFollowing ? remove(prev) : add(prev)));

    axios.post('http://127.0.0.1:5000/api/follow/toggle', {
      username: user,
      petition_id: petitionId,
      follow: !wasFollowing,
    }).catch(err => {
      console.error('Follow error:', err);
      setFollows(prev => (wasFollowing ? add(prev) : remove(prev))); // undo if the server failed
    });
  };

  const handleLogin = (username) => {
    setUser(username);
    setIsAuthenticated(true);
  };

  const handleLogout = () => {
    localStorage.removeItem('auth_token');
    localStorage.removeItem('auth_user');
    setIsAuthenticated(false);
    setUser(null);
    setFollows([]);
  };

  if (!isAuthenticated) {
    return <Auth onLogin={handleLogin} />;
  }

  const filteredData = selectedCategory === 'All' 
    ? translated 
    : translated.filter(p => p.category === selectedCategory);

  if (loading) {
    return <div style={{display:'flex', justifyContent:'center', alignItems:'center', height:'100vh', color:'#00D1FF', fontSize:'2rem'}}>Loading CivicPulse...</div>;
  }

  return (
    <div className="app-container">
      {/* Sidebar */}
      <aside className="sidebar">
        <div style={{marginBottom: '3rem'}}>
          <div style={{display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '0.5rem'}}>
            <div style={{background: 'var(--accent-cyan)', borderRadius: 'var(--radius-sm)', padding: '6px', display: 'flex'}}>
              <BrainCircuit size={24} color="#000" />
            </div>
            <div>
              <h2 style={{color: '#FFF', margin: 0, fontSize: '18px', letterSpacing: '1px'}}>CIVIC PULSE</h2>
              <div style={{color: 'var(--text-secondary)', fontSize: '10px', textTransform: 'uppercase', letterSpacing: '1px'}}>Command Center</div>
            </div>
          </div>
          <div style={{marginTop:'1.5rem', display:'flex', alignItems:'center', justifyContent:'space-between'}}>
            <div style={{fontSize:'11px', color:'var(--accent-cyan)', textTransform: 'uppercase', letterSpacing: '1px'}}>
              <span style={{display: 'inline-block', width: '6px', height: '6px', background: 'var(--accent-cyan)', borderRadius: '50%', marginRight: '6px', boxShadow: '0 0 5px var(--accent-cyan)'}}></span>
              System Active
            </div>
            <NotificationBell username={user} />
          </div>
        </div>
        
        <ul className="nav-menu">
          <li className={`nav-item ${page === 'Dashboard' ? 'active' : ''}`} onClick={() => setPage('Dashboard')}>
            <Activity size={20} /> Dashboard
          </li>
          <li className={`nav-item ${page === 'Map View' ? 'active' : ''}`} onClick={() => setPage('Map View')}>
            <MapIcon size={20} /> Map View
          </li>
          <li className={`nav-item ${page === 'AI Insights' ? 'active' : ''}`} onClick={() => setPage('AI Insights')}>
            <BrainCircuit size={20} /> AI Insights
          </li>
          <li className={`nav-item ${page === 'Leaderboard' ? 'active' : ''}`} onClick={() => setPage('Leaderboard')}>
            <Trophy size={20} /> Leaderboard
          </li>
          <li className={`nav-item ${page === 'Signing Parties' ? 'active' : ''}`} onClick={() => setPage('Signing Parties')}>
            <Users size={20} /> Signing Parties
          </li>
        </ul>
        
        <div style={{marginTop: 'auto'}}>
          <div className="analytical-label" style={{marginBottom: '0.5rem'}}>Intelligence Vector</div>
          <select 
            value={selectedCategory} 
            onChange={(e) => setSelectedCategory(e.target.value)}
            style={{marginBottom: '1rem'}}
          >
            {categories.map(c => <option key={c} value={c}>{c}</option>)}
          </select>

          <div className="analytical-label" style={{marginBottom: '0.5rem'}}>Language</div>
          <select
            value={lang}
            onChange={(e) => setLang(e.target.value)}
            style={{marginBottom: '0.5rem'}}
          >
            {Object.entries(LANGUAGES).map(([code, name]) => (
              <option key={code} value={code}>{name}</option>
            ))}
          </select>
          {translating && (
            <div style={{fontSize: '11px', color: 'var(--accent-cyan)', marginBottom: '0.5rem'}}>Translating...</div>
          )}
          
          <button className="nav-item" onClick={handleLogout} style={{width: '100%', border: 'none', background: 'transparent', marginTop: '1rem', color: 'var(--accent-red)'}}>
            <LogOut size={20} /> Sign Out
          </button>
        </div>
      </aside>

      {/* Main Content */}
      <main className="main-content">
        {page === 'Dashboard' && <Dashboard data={filteredData} />}
        {page === 'Map View' && <MapView data={filteredData} />}
        {page === 'AI Insights' && <AIInsights insights={insights} />}
        {page === 'Leaderboard' && <Leaderboard data={filteredData} follows={follows} onToggleFollow={toggleFollow} />}
        {page === 'Signing Parties' && <SigningParties username={user} petitions={translated} />}
      </main>
    </div>
  );
}

export default App;
