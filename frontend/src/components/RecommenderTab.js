
import React, { useState } from 'react';
import axios from 'axios';

const API_BASE = 'http://136.112.125.182:5001/api';

function RecommenderTab() {
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedBook, setSelectedBook] = useState(null);
  const [searchResults, setSearchResults] = useState([]);
  const [recommendations, setRecommendations] = useState([]);
  const [loading, setLoading] = useState(false);
  const [loadingRecs, setLoadingRecs] = useState(false);

  const handleSearch = async () => {
    if (!searchTerm.trim()) return;

    setLoading(true);
    setSelectedBook(null);
    setRecommendations([]);

    try {
      const response = await axios.get(
        `${API_BASE}/search?title=${encodeURIComponent(searchTerm)}&per_page=10`
      );
      setSearchResults(response.data.results || []);
    } catch (error) {
      console.error('Search error:', error);
      setSearchResults([]);
    }

    setLoading(false);
  };

  const findSimilarBooks = async (book) => {
    setSelectedBook(book);
    setLoadingRecs(true);

    try {
      // Strategy: Find books with same publishers OR search by genre if available
      const recommendations = [];
      
      // Get books by same publisher
      if (book.publishers && book.publishers.length > 0) {
        const pubResponse = await axios.get(
          `${API_BASE}/search?publisher=${encodeURIComponent(book.publishers[0])}&per_page=10`
        );
        recommendations.push(...(pubResponse.data.results || []));
      }

      // Get books from similar year range
      if (book.publish_year) {
        const yearResponse = await axios.get(
          `${API_BASE}/search?year_min=${book.publish_year - 5}&year_max=${book.publish_year + 5}&per_page=10`
        );
        recommendations.push(...(yearResponse.data.results || []));
      }

      // Remove duplicates and the original book
      const uniqueRecs = recommendations
        .filter((rec, index, self) => 
          rec.edition_id !== book.edition_id &&
          index === self.findIndex(r => r.edition_id === rec.edition_id)
        )
        .slice(0, 8);

      setRecommendations(uniqueRecs);
    } catch (error) {
      console.error('Recommendation error:', error);
      setRecommendations([]);
    }

    setLoadingRecs(false);
  };

  return (
    <div className="tab-content">
      <h2>💡 Smart Book Recommender</h2>
      <p style={{ marginBottom: '1.5rem', color: '#718096' }}>
        Find a book and discover similar titles based on publisher, year, and format
      </p>

      {!selectedBook ? (
        <div>
          <div className="search-form" style={{ gridTemplateColumns: '1fr auto' }}>
            <div className="form-group">
              <label>Search for a Book</label>
              <input
                type="text"
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                placeholder="e.g., Microsoft, Outlook, Database"
                onKeyPress={(e) => e.key === 'Enter' && handleSearch()}
              />
            </div>
            <div className="form-group" style={{ justifyContent: 'flex-end' }}>
              <label>&nbsp;</label>
              <button 
                className="btn btn-primary" 
                onClick={handleSearch}
                disabled={loading}
              >
                {loading ? 'Searching...' : 'Search'}
              </button>
            </div>
          </div>

          {loading && (
            <div className="loading">
              <div className="spinner"></div>
              <p>Searching books...</p>
            </div>
          )}

          {searchResults.length > 0 && (
            <div>
              <div className="results-header">
                <div className="results-count">
                  Select a book to find similar titles
                </div>
              </div>

              <div style={{
                display: 'grid',
                gridTemplateColumns: 'repeat(auto-fill, minmax(300px, 1fr))',
                gap: '1rem'
              }}>
                {searchResults.map(book => (
                  <div
                    key={book.edition_id}
                    onClick={() => findSimilarBooks(book)}
                    style={{
                      background: '#f7fafc',
                      border: '2px solid #e2e8f0',
                      borderRadius: '10px',
                      padding: '1.5rem',
                      cursor: 'pointer',
                      transition: 'all 0.3s ease',
                      height: '100%'
                    }}
                    onMouseEnter={(e) => {
                      e.currentTarget.style.borderColor = '#667eea';
                      e.currentTarget.style.transform = 'translateY(-4px)';
                      e.currentTarget.style.boxShadow = '0 8px 16px rgba(102, 126, 234, 0.2)';
                    }}
                    onMouseLeave={(e) => {
                      e.currentTarget.style.borderColor = '#e2e8f0';
                      e.currentTarget.style.transform = 'translateY(0)';
                      e.currentTarget.style.boxShadow = 'none';
                    }}
                  >
                    <h4 style={{ 
                      color: '#2d3748', 
                      marginBottom: '0.75rem',
                      fontSize: '1.1rem',
                      lineHeight: '1.4'
                    }}>
                      {book.title}
                    </h4>
                    <div style={{ fontSize: '0.9rem', color: '#718096', marginBottom: '0.5rem' }}>
                      <div><strong>Year:</strong> {book.publish_year || 'Unknown'}</div>
                      <div><strong>Format:</strong> {book.physical_format || 'Unknown'}</div>
                      {book.publishers && book.publishers.length > 0 && (
                        <div><strong>Publisher:</strong> {book.publishers[0]}</div>
                      )}
                    </div>
                    <div style={{ 
                      marginTop: '1rem', 
                      paddingTop: '1rem', 
                      borderTop: '1px solid #e2e8f0',
                      color: '#667eea',
                      fontSize: '0.9rem',
                      fontWeight: '600'
                    }}>
                      Click to find similar books →
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {!loading && searchResults.length === 0 && searchTerm && (
            <div className="empty-state">
              <div className="empty-state-icon">📚</div>
              <p>No books found. Try another search term.</p>
            </div>
          )}
        </div>
      ) : (
        <div>
          <button
            onClick={() => {
              setSelectedBook(null);
              setRecommendations([]);
            }}
            style={{
              padding: '0.75rem 1.5rem',
              background: '#e2e8f0',
              border: 'none',
              borderRadius: '8px',
              cursor: 'pointer',
              marginBottom: '1.5rem',
              fontSize: '1rem'
            }}
          >
            ← Back to Search
          </button>

          <div style={{
            background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
            color: 'white',
            padding: '2rem',
            borderRadius: '12px',
            marginBottom: '2rem'
          }}>
            <h3 style={{ fontSize: '1.5rem', marginBottom: '0.75rem' }}>
              📖 {selectedBook.title}
            </h3>
            <div style={{ opacity: 0.95, fontSize: '1rem' }}>
              <div><strong>Year:</strong> {selectedBook.publish_year || 'Unknown'}</div>
              <div><strong>Format:</strong> {selectedBook.physical_format || 'Unknown'}</div>
              {selectedBook.publishers && selectedBook.publishers.length > 0 && (
                <div><strong>Publisher:</strong> {selectedBook.publishers.join(', ')}</div>
              )}
              {selectedBook.number_of_pages && (
                <div><strong>Pages:</strong> {selectedBook.number_of_pages}</div>
              )}
            </div>
          </div>

          <h3 style={{ marginBottom: '1.5rem', color: '#2d3748' }}>
            💡 Books You Might Like
          </h3>

          {loadingRecs ? (
            <div className="loading">
              <div className="spinner"></div>
              <p>Finding similar books...</p>
            </div>
          ) : recommendations.length > 0 ? (
            <div style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(auto-fill, minmax(280px, 1fr))',
              gap: '1.5rem'
            }}>
              {recommendations.map(rec => (
                <div
                  key={rec.edition_id}
                  style={{
                    background: 'white',
                    border: '2px solid #e2e8f0',
                    borderRadius: '10px',
                    padding: '1.5rem',
                    transition: 'all 0.3s ease'
                  }}
                  onMouseEnter={(e) => {
                    e.currentTarget.style.borderColor = '#667eea';
                    e.currentTarget.style.boxShadow = '0 4px 12px rgba(102, 126, 234, 0.15)';
                  }}
                  onMouseLeave={(e) => {
                    e.currentTarget.style.borderColor = '#e2e8f0';
                    e.currentTarget.style.boxShadow = 'none';
                  }}
                >
                  <h4 style={{ 
                    color: '#2d3748', 
                    marginBottom: '1rem',
                    fontSize: '1.05rem',
                    lineHeight: '1.4',
                    minHeight: '3rem'
                  }}>
                    {rec.title}
                  </h4>
                  
                  <div style={{ 
                    fontSize: '0.85rem', 
                    color: '#718096',
                    display: 'flex',
                    flexDirection: 'column',
                    gap: '0.4rem'
                  }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                      <span>Year:</span>
                      <strong>{rec.publish_year || 'N/A'}</strong>
                    </div>
                    <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                      <span>Format:</span>
                      <strong>{rec.physical_format || 'N/A'}</strong>
                    </div>
                    <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                      <span>Pages:</span>
                      <strong>{rec.number_of_pages || 'N/A'}</strong>
                    </div>
                  </div>

                  {rec.publishers && rec.publishers.length > 0 && (
                    <div style={{ 
                      marginTop: '1rem', 
                      paddingTop: '1rem', 
                      borderTop: '1px solid #e2e8f0',
                      fontSize: '0.85rem',
                      color: '#4a5568'
                    }}>
                      <strong>Publisher:</strong> {rec.publishers[0]}
                    </div>
                  )}

                  {/* Similarity indicator */}
                  <div style={{
                    marginTop: '1rem',
                    padding: '0.5rem',
                    background: '#f0f4ff',
                    borderRadius: '6px',
                    fontSize: '0.8rem',
                    color: '#4299e1ff',
                    textAlign: 'center'
                  }}>
                    {rec.publishers && selectedBook.publishers && 
                     rec.publishers.some(p => selectedBook.publishers.includes(p))
                      ? '✓ Same Publisher'
                      : Math.abs((rec.publish_year || 0) - (selectedBook.publish_year || 0)) <= 5
                      ? '✓ Similar Year'
                      : '✓ Related Book'}
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="empty-state">
              <div className="empty-state-icon">💡</div>
              <p>No similar books found. Try selecting a different book.</p>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

export default RecommenderTab;