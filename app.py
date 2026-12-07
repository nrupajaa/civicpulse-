import streamlit as st
import pandas as pd
import requests
import plotly.express as px
import pydeck as pdk

st.set_page_config(page_title="CivicPulse", layout="wide", page_icon="⚡")

# ---------------- CSS ----------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

body {
    background-color: #0A0A0A;
    color: #E0E0E0;
}

/* Sidebar styling */
[data-testid="stSidebar"] {
    background-color: #111111;
    border-right: 1px solid #333;
}

/* Premium Glassmorphic Cards */
.metric-card {
    background: linear-gradient(135deg, rgba(30,30,30,0.8), rgba(20,20,20,0.8));
    backdrop-filter: blur(10px);
    border: 1px solid rgba(255,255,255,0.05);
    border-radius: 16px;
    padding: 24px;
    text-align: center;
    box-shadow: 0 8px 32px 0 rgba(0,0,0,0.3);
    transition: transform 0.3s ease;
}
.metric-card:hover {
    transform: translateY(-5px);
}
.metric-value { font-size: 2.5rem; font-weight: 800; color: #00D1FF; margin-bottom:0; }
.metric-label { font-size: 0.9rem; color: #888; text-transform: uppercase; letter-spacing: 1px; }

/* Petition Card */
.petition-card {
    background: #151515;
    border: 1px solid #2A2A2A;
    border-radius: 12px;
    padding: 20px;
    margin-bottom: 20px;
    transition: all 0.2s ease;
    cursor: pointer;
    text-decoration: none;
    color: inherit;
    display: block;
}
.petition-card:hover {
    border-color: #00D1FF;
    box-shadow: 0 0 20px rgba(0, 209, 255, 0.15);
}
.petition-title { font-size: 1.2rem; font-weight: 600; color: #FFF; margin-bottom: 10px; }
.petition-desc { font-size: 0.9rem; color: #AAA; margin-bottom: 15px; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
.badge { padding: 4px 10px; border-radius: 20px; font-size: 0.75rem; font-weight: 600; margin-right: 10px; }
.badge-surge { background-color: rgba(255, 59, 48, 0.2); color: #FF3B30; border: 1px solid rgba(255,59,48,0.3); }
.badge-category { background-color: rgba(0, 209, 255, 0.1); color: #00D1FF; border: 1px solid rgba(0,209,255,0.2); }
.stats { font-size: 0.85rem; color: #888; display:flex; justify-content:space-between; }

/* Alert Banner */
.alert-banner {
    background: linear-gradient(90deg, #FF3B3022, #FF3B3011);
    border-left: 4px solid #FF3B30;
    padding: 16px 20px;
    border-radius: 8px;
    margin-bottom: 24px;
    display: flex;
    align-items: center;
}
.alert-icon { font-size: 1.5rem; margin-right: 15px; }
.alert-text { color: #FFF; font-weight: 500; font-size: 1.05rem; }

</style>
""", unsafe_allow_html=True)

# ---------------- API DATA ----------------
@st.cache_data(ttl=60)
def fetch_data():
    try:
        petitions = requests.get("http://127.0.0.1:5000/api/petitions/trending").json()
        insights = requests.get("http://127.0.0.1:5000/api/insights").json()
        return pd.DataFrame(petitions), insights
    except:
        return pd.DataFrame(), {}

df, insights = fetch_data()

if df.empty:
    st.error("Cannot connect to backend API. Please ensure Flask is running.")
    st.stop()

# ---------------- SIDEBAR & NAVIGATION ----------------
st.sidebar.markdown("<h2 style='color:#00D1FF;'>⚡ CivicPulse</h2>", unsafe_allow_html=True)
st.sidebar.markdown("<p style='color:#888; font-size:0.9rem;'>AI Civic Intelligence</p>", unsafe_allow_html=True)

page = st.sidebar.radio("Navigation", ["Dashboard", "Map View", "AI Insights", "Leaderboard"])

st.sidebar.markdown("---")
st.sidebar.subheader("Personalization")
categories = ["All"] + list(df['category'].unique())
selected_category = st.sidebar.selectbox("Filter by Interest", categories)

if selected_category != "All":
    df = df[df['category'] == selected_category]

# ---------------- DASHBOARD ----------------
if page == "Dashboard":
    st.title("Live Momentum Dashboard")
    
    surges = df[df['surge']]
    
    if not surges.empty:
        top_surge = surges.iloc[0]
        st.markdown(f"""
        <div class="alert-banner">
            <span class="alert-icon">🔥</span>
            <div class="alert-text">
                Surge Alert: <strong>{top_surge['title']}</strong> is gaining rapid momentum! 
                (+{top_surge['growth']} signatures recently)
            </div>
        </div>
        """, unsafe_allow_html=True)
        
    c1, c2, c3 = st.columns(3)
    c1.markdown(f'<div class="metric-card"><p class="metric-value">{len(df)}</p><p class="metric-label">Active Petitions</p></div>', unsafe_allow_html=True)
    c2.markdown(f'<div class="metric-card"><p class="metric-value">{len(surges)}</p><p class="metric-label">Momentum Surges</p></div>', unsafe_allow_html=True)
    c3.markdown(f'<div class="metric-card"><p class="metric-value">{df["current_signatures"].sum():,}</p><p class="metric-label">Total Signatures</p></div>', unsafe_allow_html=True)
    
    st.markdown("### 🔥 Trending Petitions")
    
    for _, row in df.head(10).iterrows():
        surge_badge = '<span class="badge badge-surge">🔥 Surge</span>' if row['surge'] else ''
        st.markdown(f"""
        <a href="{row['url']}" target="_blank" class="petition-card" style="text-decoration:none;">
            <div class="petition-title">{row['title']}</div>
            <div class="petition-desc">{row['description']}</div>
            <div>
                {surge_badge}
                <span class="badge badge-category">{row['category']}</span>
            </div>
            <div style="margin-top:15px;" class="stats">
                <span>Signatures: <strong>{row['current_signatures']}</strong> / {row['target_signatures']}</span>
                <span>Momentum Score: <strong style="color:#00D1FF;">{row['momentum_score']}</strong></span>
            </div>
        </a>
        """, unsafe_allow_html=True)

# ---------------- MAP VIEW ----------------
elif page == "Map View":
    st.title("🌍 Geospatial Momentum Heatmap")
    st.markdown("Visualize where civic activity is surging in real-time.")
    
    if not df.empty and 'lat' in df.columns and 'lon' in df.columns:
        # Filter out NaN coords
        map_df = df.dropna(subset=['lat', 'lon'])
        
        layer = pdk.Layer(
            'HeatmapLayer',
            data=map_df,
            opacity=0.9,
            get_position='[lon, lat]',
            get_weight='momentum_score',
            radiusPixels=50,
        )
        
        view_state = pdk.ViewState(
            longitude=-95.0,
            latitude=38.0,
            zoom=3,
            pitch=0
        )
        
        st.pydeck_chart(pdk.Deck(layers=[layer], initial_view_state=view_state, map_style='mapbox://styles/mapbox/dark-v10'))
    else:
        st.info("No geospatial data available for current selection.")

# ---------------- AI INSIGHTS ----------------
elif page == "AI Insights":
    st.title("🧠 AI Intelligence")
    
    if insights:
        c1, c2 = st.columns(2)
        
        with c1:
            st.subheader("Petition Categories")
            cat_df = pd.DataFrame(insights["categories"])
            if not cat_df.empty:
                fig = px.pie(cat_df, names='name', values='value', hole=0.6, 
                             color_discrete_sequence=px.colors.sequential.Aggrnyl)
                fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_color="#FFF")
                st.plotly_chart(fig, use_container_width=True)
                
        with c2:
            st.subheader("Overall Sentiment")
            sent_df = pd.DataFrame(insights["sentiments"])
            if not sent_df.empty:
                fig = px.bar(sent_df, x='name', y='value', color='name',
                             color_discrete_map={"Positive":"#22C55E", "Neutral":"#888", "Negative":"#FF3B30"})
                fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_color="#FFF")
                st.plotly_chart(fig, use_container_width=True)

# ---------------- LEADERBOARD ----------------
elif page == "Leaderboard":
    st.title("🏆 Leaderboard")
    st.markdown("Top petitions by total signatures.")
    
    top = df.sort_values(by="current_signatures", ascending=False).head(10)
    
    for i, row in enumerate(top.iterrows(), 1):
        r = row[1]
        st.markdown(f"""
        <div class="petition-card">
            <h3 style="margin:0; color:#00D1FF;">#{i}</h3>
            <div class="petition-title" style="margin-top:10px;">{r['title']}</div>
            <div class="stats" style="margin-top:10px;">
                <span>Total Signatures: <strong>{r['current_signatures']:,}</strong></span>
                <span>Category: <strong>{r['category']}</strong></span>
            </div>
        </div>
        """, unsafe_allow_html=True)