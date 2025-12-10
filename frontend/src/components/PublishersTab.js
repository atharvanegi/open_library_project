// File: frontend/src/components/PublishersTab.js
import React, { useState, useEffect } from 'react';
import axios from 'axios';

const API_BASE = 'http://136.112.125.182:5001/api';

function PublishersTab() {
  const [publishers, setPublishers] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadPublishers();
  }, []);

  const loadPublishers = async () => {
    setLoading(true);
    try {
      const response = await axios.get(`${API_BASE}/analytics/publishers?limit=30`);
      setPublishers(response.data.publishers || []);
    } catch (error) {
      console.error('Error loading publishers:', error);
    }
    setLoading(false);
  };

  if (loading) {
    return (
      <div className="tab-content">
        <div className="loading">
          <div className="spinner"></div>
          <p>Loading publisher analytics...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="tab-content">
      <h2>🏢 Publisher Analytics</h2>
      <p style={{ marginBottom: '1.5rem', color: '#718096' }}>
        Top publishers by number of editions in our database
      </p>

      {publishers.length > 0 && (
        <div className="stats-grid">
          <div className="stat-card">
            <h3>Top Publisher</h3>
            <div className="stat-value" style={{ fontSize: '1.2rem' }}>
              {publishers[0].publisher}
            </div>
          </div>
          <div className="stat-card">
            <h3>Their Editions</h3>
            <div className="stat-value">{publishers[0].total_editions}</div>
          </div>
          <div className="stat-card">
            <h3>Total Publishers</h3>
            <div className="stat-value">{publishers.length}</div>
          </div>
        </div>
      )}

      <table className="data-table">
        <thead>
          <tr>
            <th>Rank</th>
            <th>Publisher</th>
            <th>Editions</th>
            <th>Unique Works</th>
            <th>Avg Pages</th>
            <th>Years Active</th>
            <th>Formats</th>
          </tr>
        </thead>
        <tbody>
          {publishers.map((pub, index) => (
            <tr key={pub.publisher_id}>
              <td><strong>#{index + 1}</strong></td>
              <td>{pub.publisher}</td>
              <td>{pub.total_editions.toLocaleString()}</td>
              <td>{pub.unique_works.toLocaleString()}</td>
              <td>{pub.avg_pages || 'N/A'}</td>
              <td>{pub.first_year} - {pub.latest_year}</td>
              <td>{pub.format_count}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export default PublishersTab;