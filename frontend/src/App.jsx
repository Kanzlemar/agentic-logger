import React from 'react';
import './App.css';
import ActivityDashboard from './components/ActivityDashboard';

function App() {
  return (
    <div className="App">
      <nav className="app-navbar">
        <div className="navbar-brand">
          <h1>🚀 Agentic Logger</h1>
          <p className="navbar-subtitle">Personal Activity Intelligence System</p>
        </div>
      </nav>

      <main className="app-main">
        <ActivityDashboard />
      </main>

      <footer className="app-footer">
        <p>© 2026 Agentic Logger | Real-time Personal Activity Tracking</p>
      </footer>
    </div>
  );
}

export default App;
