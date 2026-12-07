# CivicPulse Platform

CivicPulse is an AI-powered civic intelligence platform that tracks sudden surges in petition momentum. 
It features a decoupled architecture with a Python/Flask backend and a React (Vite) frontend.

## Prerequisites

Before running the project, you need to have the following installed on your machine:
1. **Python (3.8+)**: For the backend API and machine learning models.
2. **Node.js & npm**: For the React frontend.

## Setup Instructions

### 1. Backend Setup (Python)
Open a terminal in the root directory of this project and install the required Python packages:

```bash
pip install -r requirements.txt
```

*(Optional but recommended): Initialize the database if starting fresh:*
```bash
python init_db.py
```

### 2. Frontend Setup (React)
Open a new terminal, navigate to the `frontend` folder, and install the Node modules:

```bash
cd frontend
npm install
```

## How to Run the Application

I have provided a `start.bat` script that will automatically launch both the backend and frontend at the same time.

Simply double-click **`start.bat`** in Windows Explorer. 

Alternatively, you can run them manually in two separate terminals:
- Terminal 1: `python api.py`
- Terminal 2: `cd frontend && npm run dev`

The dashboard will be available at `http://localhost:5173`.

### Demo Login
If prompted for a login, you can create a new account by clicking "Don't have an account? Sign up", or use the demo credentials if they exist in the shared database.
