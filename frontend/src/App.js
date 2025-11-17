import React, { useState } from 'react';
import './App.css';
import SearchTab from './components/SearchTab';
import ISBNTab from './components/ISBNTab';
import AnalyticsTab from './components/AnalyticsTab';
import AuthorTab from './components/Authortab';
import CommunityTab from './components/Communitytab';

function App() {
  const [activeTab, setActiveTab] = useState('search');

  return (
    <div className="App">
      <header className="App-header">
        <h1>📚 Open Library Edition Discovery</h1>
        <p className="subtitle">Search, Analyze, and Explore 10,000+ Book Editions</p>
        
        <nav className="tab-nav">
          <button 
            className={activeTab === 'search' ? 'active' : ''}
            onClick={() => setActiveTab('search')}
          >
            🔍 Search
          </button>
          <button 
            className={activeTab === 'isbn' ? 'active' : ''}
            onClick={() => setActiveTab('isbn')}
          >
            📖 ISBN
          </button>
          <button 
            className={activeTab === 'analytics' ? 'active' : ''}
            onClick={() => setActiveTab('analytics')}
          >
            📊 Analytics
          </button>
          <button 
            className={activeTab === 'authors' ? 'active' : ''}
            onClick={() => setActiveTab('authors')}
          >
            👤 Authors
          </button>
          <button 
            className={activeTab === 'community' ? 'active' : ''}
            onClick={() => setActiveTab('community')}
          >
            📚 Community
          </button>
        </nav>
      </header>

      <main className="App-main">
        {activeTab === 'search' && <SearchTab />}
        {activeTab === 'isbn' && <ISBNTab />}
        {activeTab === 'analytics' && <AnalyticsTab />}
        {activeTab === 'authors' && <AuthorTab />}
        {activeTab === 'community' && <CommunityTab />}
      </main>

      <footer className="App-footer">
        <p>CS 554 Database Systems Project | Atharva Negi & Lovely Yeswanth Panchumarthi | Emory University</p>
      </footer>
    </div>
  );
}

export default App;