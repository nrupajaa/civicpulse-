# Google Stitch Frontend Generation Prompt

**Copy and paste the prompt below into Google Stitch (or any AI frontend generation tool like v0, Project IDX, etc.) to generate your professional-grade UI for CivicPulse.**

***

### 🎯 System Role & Project Overview
Act as an expert Frontend Developer and UI/UX Designer. Generate a complete, professional-grade React (Vite) frontend for **CivicPulse**—an AI-powered civic intelligence platform that tracks sudden surges in petition momentum. 

### 🎨 Design Aesthetics & UI Rules
- **Theme:** Premium, state-of-the-art Dark Mode UI. Avoid generic flat designs.
- **Style:** Use modern glassmorphism (translucent backgrounds, soft background blur), subtle neon accents (like cyber-blue or electric-purple for momentum indicators), and sleek 3D-inspired elements.
- **Typography:** Modern sans-serif fonts (e.g., Inter, Roboto, or Outfit) with excellent hierarchy.
- **Interactions:** Dynamic micro-animations on hover, smooth transitions between states, and engaging loading states. 
- **Styling:** Use raw Vanilla CSS (with CSS variables for tokens) or Tailwind CSS (if standard for the generator).

### 🧩 Pages & Components to Generate

Please provide the code and styling for the following components, ensuring they are cohesive and follow the design rules above:

#### 1. Authentication Page (`Auth.jsx`)
- **Purpose:** Secure user login and registration.
- **Features:** Toggle between Sign In and Sign Up. Include fields for Email, Password, and a "Sign in with Google/Demo Account" button.
- **Vibe:** A centered, floating glassmorphic card over a deep, dark animated gradient background.

#### 2. Main Dashboard (`Dashboard.jsx`)
- **Purpose:** The central command center for real-time civic momentum.
- **Features:** 
  - A sleek sidebar or top navigation bar.
  - High-level metric cards (e.g., "Total Petitions Tracked", "Active Momentum Surges", "Overall Civic Sentiment").
  - A main chart area (using Recharts-like mock data) showing petition momentum over time.
- **Vibe:** Data-heavy but uncluttered, using glowing lines for charts and distinct, elevated widget cards.

#### 3. Trending Leaderboard (`Leaderboard.jsx`)
- **Purpose:** Display the most active and rapidly growing petitions.
- **Features:** A ranked list or grid of petitions. Each item should show the petition title, current signature count, a "momentum velocity" indicator (e.g., +500 sigs/hr with a green up-arrow), and a mini sparkline chart.
- **Vibe:** Competitive and urgent, drawing attention to fast-moving civic issues.

#### 4. AI Sentiment & Insights (`AIInsights.jsx`)
- **Purpose:** Display the results of our Random Forest and VADER NLP models.
- **Features:** 
  - Sentiment breakdown (Positive/Neutral/Negative) using a styled donut chart or progress bars.
  - "Key Drivers" tags highlighting why a petition is surging.
  - An "AI Prediction Confidence" score gauge.
- **Vibe:** Analytical and high-tech, making complex ML data look accessible and actionable.

#### 5. Geographic Map View (`MapView.jsx`)
- **Purpose:** Show where petition signatures and civic activity are originating.
- **Features:** A mock interactive map interface with glowing heat-map dots or pulse animations indicating activity hotspots across regions.
- **Vibe:** Global command-center aesthetic, utilizing a dark-styled map layer with bright, high-contrast data points.

### 🛠 Technical Constraints
- Provide modular, reusable React functional components.
- Include mock data so the designs are fully populated and visually complete upon rendering.
- Ensure all components are fully responsive (Mobile, Tablet, Desktop).
- If using external libraries for icons (e.g., Lucide React) or charts (e.g., Recharts), please include the import statements and wrap them cleanly.

**Generate the complete structure, styles, and component code based on these requirements.**
