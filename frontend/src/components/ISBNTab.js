// File: frontend/src/components/ISBNTab.js
import React, { useState } from 'react';
import axios from 'axios';

const API_BASE = 'http://136.112.125.182:5001/api';

function ISBNTab() {
  const [isbn, setIsbn] = useState('');
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleLookup = async () => {
    if (!isbn.trim()) {
      setError('Please enter an ISBN');
      return;
    }

    setLoading(true);
    setError('');
    setResult(null);

    try {
      const response = await axios.get(`${API_BASE}/isbn/${isbn.trim()}`);
      setResult(response.data);
    } catch (err) {
      if (err.response && err.response.status === 404) {
        setError('ISBN not found in database');
      } else {
        setError('Error looking up ISBN');
      }
    }

    setLoading(false);
  };

  return (
    <div className="tab-content">
      <h2>ISBN Lookup</h2>
      <p style={{ marginBottom: '1.5rem', color: '#718096' }}>
        Enter an ISBN to find the book and see all editions of the same work
      </p>

      <div className="search-form" style={{ gridTemplateColumns: '1fr auto' }}>
        <div className="form-group">
          <label>ISBN (10 or 13 digits)</label>
          <input
            type="text"
            value={isbn}
            onChange={(e) => setIsbn(e.target.value)}
            placeholder="e.g., 9780110330488"
            onKeyPress={(e) => e.key === 'Enter' && handleLookup()}
          />
        </div>
        <div className="form-group" style={{ justifyContent: 'flex-end' }}>
          <label>&nbsp;</label>
          <button 
            className="btn btn-primary" 
            onClick={handleLookup}
            disabled={loading}
          >
            {loading ? 'Looking up...' : 'Lookup'}
          </button>
        </div>
      </div>

      {error && (
        <div className="error-message">
          {error}
        </div>
      )}

      {loading && (
        <div className="loading">
          <div className="spinner"></div>
          <p>Searching for ISBN...</p>
        </div>
      )}

      {result && !loading && (
        <div>
          <div className="stats-grid">
            <div className="stat-card">
              <h3>ISBN Searched</h3>
              <div className="stat-value" style={{ fontSize: '1.5rem' }}>{result.isbn}</div>
            </div>
            <div className="stat-card">
              <h3>Editions Found</h3>
              <div className="stat-value">{result.edition_count}</div>
            </div>
            <div className="stat-card">
              <h3>Work ID</h3>
              <div className="stat-value" style={{ fontSize: '1rem' }}>
                {result.work_id || 'N/A'}
              </div>
            </div>
          </div>

          <div className="results-header">
            <div className="results-count">
              All Editions ({result.edition_count})
            </div>
          </div>

          {result.editions.map(edition => (
            <div key={edition.edition_id} className="book-card">
              <h3>{edition.title}</h3>
              {edition.subtitle && <p className="book-subtitle">{edition.subtitle}</p>}
              
              <div className="book-details">
                {edition.publish_year && (
                  <div className="book-detail-item">
                    <span className="book-detail-label">Year:</span>
                    <span>{edition.publish_year}</span>
                  </div>
                )}
                {edition.physical_format && (
                  <div className="book-detail-item">
                    <span className="book-detail-label">Format:</span>
                    <span>{edition.physical_format}</span>
                  </div>
                )}
                {edition.number_of_pages && (
                  <div className="book-detail-item">
                    <span className="book-detail-label">Pages:</span>
                    <span>{edition.number_of_pages}</span>
                  </div>
                )}
                {edition.edition_name && (
                  <div className="book-detail-item">
                    <span className="book-detail-label">Edition:</span>
                    <span>{edition.edition_name}</span>
                  </div>
                )}
              </div>

              {edition.publishers && edition.publishers.length > 0 && (
                <div className="book-publishers">
                  <strong>Publishers:</strong> {edition.publishers.join(', ')}
                </div>
              )}

              {edition.isbns && edition.isbns.length > 0 && (
                <div className="book-isbns">
                  <strong>ISBNs:</strong> {edition.isbns.join(', ')}
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default ISBNTab;