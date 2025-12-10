import React, { useState, useEffect } from 'react';
import axios from 'axios';

const API_BASE = 'http://136.112.125.182:5001/api';

function CommunityTab() {
  const [activeView, setActiveView] = useState('trending');
  const [trending, setTrending] = useState([]);
  const [underrated, setUnderrated] = useState([]);
  const [communityStats, setCommunityStats] = useState(null);
  const [loading, setLoading] = useState(false);
  const [timeWindow, setTimeWindow] = useState(365);
  const [shelf, setShelf] = useState('Want to Read');

  useEffect(() => {
    if (activeView === 'trending') {
      loadTrending();
    } else if (activeView === 'underrated') {
      loadUnderrated();
    } else if (activeView === 'stats') {
      loadCommunityStats();
    }
  }, [activeView, timeWindow, shelf]);

  const loadTrending = async () => {
    setLoading(true);
    try {
      const response = await axios.get(`${API_BASE}/community/trending?days=${timeWindow}&shelf=${encodeURIComponent(shelf)}&limit=20`);
      setTrending(response.data.trending || []);
    } catch (error) {
      console.error('Error loading trending:', error);
    }
    setLoading(false);
  };

  const loadUnderrated = async () => {
    setLoading(true);
    try {
      const response = await axios.get(`${API_BASE}/community/underrated?limit=30`);
      setUnderrated(response.data.underrated_gems || []);
    } catch (error) {
      console.error('Error loading underrated:', error);
    }
    setLoading(false);
  };

  const loadCommunityStats = async () => {
    setLoading(true);
    try {
      const response = await axios.get(`${API_BASE}/community/stats`);
      setCommunityStats(response.data);
    } catch (error) {
      console.error('Error loading community stats:', error);
    }
    setLoading(false);
  };

  return (
    <div className="tab-content">
      <h2>📚 Community Reading Trends</h2>
      <p style={{ marginBottom: '1.5rem', color: '#718096' }}>
        Discover what the community is reading and rating
      </p>

      <nav className="tab-nav" style={{ marginBottom: '2rem' }}>
        <button 
          className={activeView === 'trending' ? 'active' : ''}
          onClick={() => setActiveView('trending')}
          style={{
            padding: '0.75rem 1.5rem',
            background: activeView === 'trending' ? 'linear-gradient(135deg, #4299e1 0%, #3182ce 100%)' : '#e2e8f0',
            color: activeView === 'trending' ? 'white' : '#4a5568',
            border: 'none',
            borderRadius: '8px',
            cursor: 'pointer',
            marginRight: '0.5rem',
            fontWeight: '600'
          }}
        >
          🔥 Trending Books
        </button>
        <button 
          className={activeView === 'underrated' ? 'active' : ''}
          onClick={() => setActiveView('underrated')}
          style={{
            padding: '0.75rem 1.5rem',
            background: activeView === 'underrated' ? 'linear-gradient(135deg, #4299e1 0%, #3182ce 100%)' : '#e2e8f0',
            color: activeView === 'underrated' ? 'white' : '#4a5568',
            border: 'none',
            borderRadius: '8px',
            cursor: 'pointer',
            marginRight: '0.5rem',
            fontWeight: '600'
          }}
        >
          💎 Underrated Gems
        </button>
        <button 
          className={activeView === 'stats' ? 'active' : ''}
          onClick={() => setActiveView('stats')}
          style={{
            padding: '0.75rem 1.5rem',
            background: activeView === 'stats' ? 'linear-gradient(135deg, #4299e1 0%, #3182ce 100%)' : '#e2e8f0',
            color: activeView === 'stats' ? 'white' : '#4a5568',
            border: 'none',
            borderRadius: '8px',
            cursor: 'pointer',
            fontWeight: '600'
          }}
        >
          📊 Community Stats
        </button>
      </nav>

      {activeView === 'trending' && (
        <div>
          <div style={{ marginBottom: '1.5rem', display: 'flex', gap: '1rem' }}>
            <div>
              <label style={{ display: 'block', marginBottom: '0.5rem', fontWeight: '600', color: '#4a5568' }}>
                Time Window
              </label>
              <select 
                value={timeWindow} 
                onChange={(e) => setTimeWindow(Number(e.target.value))}
                style={{
                  padding: '0.5rem',
                  border: '2px solid #e2e8f0',
                  borderRadius: '6px',
                  fontSize: '1rem'
                }}
              >
                <option value={30}>Last 30 Days</option>
                <option value={90}>Last 90 Days</option>
                <option value={180}>Last 6 Months</option>
                <option value={365}>Last Year</option>
              </select>
            </div>
            <div>
              <label style={{ display: 'block', marginBottom: '0.5rem', fontWeight: '600', color: '#4a5568' }}>
                Shelf
              </label>
              <select 
                value={shelf} 
                onChange={(e) => setShelf(e.target.value)}
                style={{
                  padding: '0.5rem',
                  border: '2px solid #e2e8f0',
                  borderRadius: '6px',
                  fontSize: '1rem'
                }}
              >
                <option value="Want to Read">Want to Read</option>
                <option value="Currently Reading">Currently Reading</option>
                <option value="Already Read">Already Read</option>
              </select>
            </div>
          </div>

          {loading ? (
            <div className="loading">
              <div className="spinner"></div>
              <p>Loading trending books...</p>
            </div>
          ) : trending.length > 0 ? (
            <table className="data-table">
              <thead>
                <tr style={{ background: 'linear-gradient(135deg, #4299e1 0%, #3182ce 100%)' }}>
                  <th>Rank</th>
                  <th>Title</th>
                  <th>Additions</th>
                  <th>Avg Rating</th>
                  <th>Ratings</th>
                  <th>Reads</th>
                </tr>
              </thead>
              <tbody>
                {trending.map((item, index) => (
                  <tr key={item.work_id}>
                    <td><strong>#{index + 1}</strong></td>
                    <td>{item.title || item.work_id}</td>
                    <td>{item.additions?.toLocaleString()}</td>
                    <td>
                      {item.avg_rating ? (
                        <span>
                          {Number(item.avg_rating).toFixed(1)} ⭐
                        </span>
                      ) : (
                        <span style={{ color: '#a0aec0' }}>No ratings</span>
                      )}
                    </td>
                    <td>{item.rating_count || 0}</td>
                    <td>{item.reads || 0}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          ) : (
            <div className="empty-state">
              <div className="empty-state-icon">📚</div>
              <p>No trending books in this time window</p>
            </div>
          )}
        </div>
      )}

      {activeView === 'underrated' && (
        <div>
          <p style={{ marginBottom: '1.5rem', color: '#718096', fontSize: '1rem' }}>
            High-rated books with fewer than 50 reads - hidden gems!
          </p>

          {loading ? (
            <div className="loading">
              <div className="spinner"></div>
              <p>Finding underrated gems...</p>
            </div>
          ) : underrated.length > 0 ? (
            <table className="data-table">
              <thead>
                <tr style={{ background: 'linear-gradient(135deg, #4299e1 0%, #3182ce 100%)' }}>
                  <th>Rank</th>
                  <th>Title</th>
                  <th>Avg Rating</th>
                  <th>Total Ratings</th>
                  <th>Reads</th>
                </tr>
              </thead>
              <tbody>
                {underrated.map((book, index) => (
                  <tr key={book.work_id}>
                    <td><strong>#{index + 1}</strong></td>
                    <td style={{ maxWidth: '400px' }}>{book.title || book.work_id}</td>
                    <td>
                      <span style={{ 
                        fontSize: '1.1rem', 
                        fontWeight: '700', 
                        color: '#4299e1' 
                      }}>
                        {Number(book.avg_rating).toFixed(1)} ⭐
                      </span>
                    </td>
                    <td>{book.rating_count}</td>
                    <td>{book.reads || 0}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          ) : (
            <div className="empty-state">
              <div className="empty-state-icon">💎</div>
              <p>No underrated gems found with current criteria</p>
            </div>
          )}
        </div>
      )}

      {activeView === 'stats' && (
        <div>
          {loading ? (
            <div className="loading">
              <div className="spinner"></div>
              <p>Loading community statistics...</p>
            </div>
          ) : communityStats ? (
            <div>
              <div className="stats-grid">
                <div className="stat-card" style={{ background: 'linear-gradient(135deg, #4299e1ff 0%, #3182ce 100%)' }}>
                  <h3>Total Ratings</h3>
                  <div className="stat-value">{communityStats.overall?.total_ratings?.toLocaleString()}</div>
                </div>
                <div className="stat-card" style={{ background: 'linear-gradient(135deg, #48bb78 0%, #38a169 100%)' }}>
                  <h3>Total Reading Logs</h3>
                  <div className="stat-value">{communityStats.overall?.total_logs?.toLocaleString()}</div>
                </div>
                <div className="stat-card" style={{ background: 'linear-gradient(135deg, #ed8936 0%, #dd6b20 100%)' }}>
                  <h3>Rated Works</h3>
                  <div className="stat-value">{communityStats.overall?.rated_works?.toLocaleString()}</div>
                </div>
                <div className="stat-card" style={{ background: 'linear-gradient(135deg, #9f7aea 0%, #805ad5 100%)' }}>
                  <h3>Global Avg Rating</h3>
                  <div className="stat-value">{communityStats.overall?.global_avg_rating}</div>
                </div>
              </div>
            </div>
          ) : (
            <div className="error-message">Failed to load community statistics</div>
          )}
        </div>
      )}
    </div>
  );
}

export default CommunityTab;