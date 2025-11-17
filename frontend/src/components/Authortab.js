import React, { useState } from 'react';
import axios from 'axios';

const API_BASE = 'http://localhost:5001/api';

function AuthorTab() {
  const [activeView, setActiveView] = useState('search');
  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState([]);
  const [prolificAuthors, setProlificAuthors] = useState([]);
  const [collaborativeWorks, setCollaborativeWorks] = useState([]);
  const [loading, setLoading] = useState(false);

  const handleSearch = async () => {
    if (!searchQuery.trim()) return;
    
    setLoading(true);
    try {
      const response = await axios.get(`${API_BASE}/authors/search?q=${encodeURIComponent(searchQuery)}&limit=20`);
      setSearchResults(response.data.authors || []);
    } catch (error) {
      console.error('Error searching authors:', error);
      setSearchResults([]);
    }
    setLoading(false);
  };

  const loadProlificAuthors = async () => {
    setLoading(true);
    try {
      const response = await axios.get(`${API_BASE}/authors/prolific?limit=50`);
      setProlificAuthors(response.data.authors || []);
    } catch (error) {
      console.error('Error loading prolific authors:', error);
    }
    setLoading(false);
  };

  const loadCollaborativeWorks = async () => {
    setLoading(true);
    try {
      const response = await axios.get(`${API_BASE}/authors/collaborative?limit=50&min_authors=2`);
      setCollaborativeWorks(response.data.works || []);
    } catch (error) {
      console.error('Error loading collaborative works:', error);
    }
    setLoading(false);
  };

  React.useEffect(() => {
    if (activeView === 'prolific') {
      loadProlificAuthors();
    } else if (activeView === 'collaborative') {
      loadCollaborativeWorks();
    }
  }, [activeView]);

  return (
    <div className="tab-content">
      <h2>👥 Author Intelligence</h2>
      <p style={{ marginBottom: '1.5rem', color: '#718096' }}>
        Explore authors, their works, and collaborations
      </p>

      <nav className="tab-nav" style={{ marginBottom: '2rem' }}>
        <button 
          className={activeView === 'search' ? 'active' : ''}
          onClick={() => setActiveView('search')}
          style={{
            padding: '0.75rem 1.5rem',
            background: activeView === 'search' ? '#667eea' : '#e2e8f0',
            color: activeView === 'search' ? 'white' : '#4a5568',
            border: 'none',
            borderRadius: '8px',
            cursor: 'pointer',
            marginRight: '0.5rem',
            fontWeight: '600'
          }}
        >
          Search Authors
        </button>
        <button 
          className={activeView === 'prolific' ? 'active' : ''}
          onClick={() => setActiveView('prolific')}
          style={{
            padding: '0.75rem 1.5rem',
            background: activeView === 'prolific' ? '#667eea' : '#e2e8f0',
            color: activeView === 'prolific' ? 'white' : '#4a5568',
            border: 'none',
            borderRadius: '8px',
            cursor: 'pointer',
            marginRight: '0.5rem',
            fontWeight: '600'
          }}
        >
          Prolific Authors
        </button>
        <button 
          className={activeView === 'collaborative' ? 'active' : ''}
          onClick={() => setActiveView('collaborative')}
          style={{
            padding: '0.75rem 1.5rem',
            background: activeView === 'collaborative' ? '#667eea' : '#e2e8f0',
            color: activeView === 'collaborative' ? 'white' : '#4a5568',
            border: 'none',
            borderRadius: '8px',
            cursor: 'pointer',
            fontWeight: '600'
          }}
        >
          Collaborative Works
        </button>
      </nav>

      {activeView === 'search' && (
        <div>
          <div className="search-form" style={{ gridTemplateColumns: '1fr auto', marginBottom: '2rem' }}>
            <div className="form-group">
              <label>Author Name</label>
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder="e.g., Tolkien, Rowling, King..."
                onKeyPress={(e) => e.key === 'Enter' && handleSearch()}
              />
            </div>
            <div className="form-group" style={{ justifyContent: 'flex-end' }}>
              <label>&nbsp;</label>
              <button 
                className="btn btn-primary" 
                onClick={handleSearch}
                disabled={loading || !searchQuery.trim()}
              >
                {loading ? 'Searching...' : 'Search'}
              </button>
            </div>
          </div>

          {loading ? (
            <div className="loading">
              <div className="spinner"></div>
              <p>Searching authors...</p>
            </div>
          ) : searchResults.length > 0 ? (
            <div>
              <div className="results-header">
                <div className="results-count">
                  {searchResults.length} author{searchResults.length !== 1 ? 's' : ''} found
                </div>
              </div>

              <table className="data-table">
                <thead>
                  <tr>
                    <th>Author</th>
                    <th>Works</th>
                    <th>Editions</th>
                    <th>Birth Year</th>
                    <th>Death Year</th>
                  </tr>
                </thead>
                <tbody>
                  {searchResults.map((author) => (
                    <tr key={author.author_id}>
                      <td><strong>{author.name}</strong></td>
                      <td>{author.work_count}</td>
                      <td>{author.edition_count}</td>
                      <td>{author.birth_date || '-'}</td>
                      <td>{author.death_date || '-'}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : searchQuery && !loading ? (
            <div className="empty-state">
              <div className="empty-state-icon">🔍</div>
              <p>No authors found matching "{searchQuery}"</p>
            </div>
          ) : null}
        </div>
      )}

      {activeView === 'prolific' && (
        <div>
          <p style={{ marginBottom: '1rem', color: '#718096' }}>
            Authors ranked by number of works in our database
          </p>

          {loading ? (
            <div className="loading">
              <div className="spinner"></div>
              <p>Loading prolific authors...</p>
            </div>
          ) : prolificAuthors.length > 0 ? (
            <div>
              <div className="stats-grid" style={{ marginBottom: '2rem' }}>
                <div className="stat-card">
                  <h3>Total Authors</h3>
                  <div className="stat-value">{prolificAuthors.length}</div>
                </div>
                <div className="stat-card">
                  <h3>Most Productive</h3>
                  <div className="stat-value" style={{ fontSize: '1.2rem' }}>
                    {prolificAuthors[0]?.name}
                  </div>
                </div>
                <div className="stat-card">
                  <h3>Their Works</h3>
                  <div className="stat-value">{prolificAuthors[0]?.work_count}</div>
                </div>
              </div>

              <table className="data-table">
                <thead>
                  <tr>
                    <th>Rank</th>
                    <th>Author</th>
                    <th>Works</th>
                    <th>Editions</th>
                    <th>Active Years</th>
                  </tr>
                </thead>
                <tbody>
                  {prolificAuthors.map((author, index) => (
                    <tr key={author.author_id}>
                      <td><strong>#{index + 1}</strong></td>
                      <td>{author.name}</td>
                      <td>{author.work_count}</td>
                      <td>{author.edition_count}</td>
                      <td>{author.active_years || '-'}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <div className="empty-state">
              <div className="empty-state-icon">📚</div>
              <p>No author data available</p>
            </div>
          )}
        </div>
      )}

      {activeView === 'collaborative' && (
        <div>
          <p style={{ marginBottom: '1rem', color: '#718096' }}>
            Books written by multiple authors
          </p>

          {loading ? (
            <div className="loading">
              <div className="spinner"></div>
              <p>Finding collaborative works...</p>
            </div>
          ) : collaborativeWorks.length > 0 ? (
            <div>
              <div className="stats-grid" style={{ marginBottom: '2rem' }}>
                <div className="stat-card">
                  <h3>Collaborative Works</h3>
                  <div className="stat-value">{collaborativeWorks.length}</div>
                </div>
                <div className="stat-card">
                  <h3>Most Coauthors</h3>
                  <div className="stat-value">
                    {Math.max(...collaborativeWorks.map(w => w.author_count))}
                  </div>
                </div>
              </div>

              <table className="data-table">
                <thead>
                  <tr>
                    <th>Work Title</th>
                    <th>Authors</th>
                    <th>Author Count</th>
                    <th>First Published</th>
                    <th>Editions</th>
                  </tr>
                </thead>
                <tbody>
                  {collaborativeWorks.map((work, index) => (
                    <tr key={index}>
                      <td><strong>{work.title}</strong></td>
                      <td>{work.authors}</td>
                      <td>{work.author_count}</td>
                      <td>{work.first_published || 'Unknown'}</td>
                      <td>{work.edition_count || 0}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <div className="empty-state">
              <div className="empty-state-icon">🤝</div>
              <p>No collaborative works found in current dataset</p>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

export default AuthorTab;