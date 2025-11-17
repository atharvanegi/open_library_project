
import React, { useState } from 'react';
import axios from 'axios';

const API_BASE = 'http://localhost:5001/api';

function SearchTab() {
  const [filters, setFilters] = useState({
    title: '',
    publisher: '',
    year_min: '',
    year_max: '',
    format: ''
  });
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [searched, setSearched] = useState(false);

  const handleSearch = async () => {
    setLoading(true);
    setSearched(true);
    
    try {
      // Build query params
      const params = new URLSearchParams();
      Object.entries(filters).forEach(([key, value]) => {
        if (value) params.append(key, value);
      });
      params.append('per_page', 20);
      
      const response = await axios.get(`${API_BASE}/search?${params}`);
      setResults(response.data.results || []);
    } catch (error) {
      console.error('Search error:', error);
      setResults([]);
    }
    
    setLoading(false);
  };

  const handleInputChange = (e) => {
    setFilters({
      ...filters,
      [e.target.name]: e.target.value
    });
  };

  return (
    <div className="tab-content">
      <h2>🔍 Search Books</h2>
      
      <div className="search-form">
        <div className="form-group">
          <label>Title</label>
          <input
            type="text"
            name="title"
            value={filters.title}
            onChange={handleInputChange}
            placeholder="e.g., Hobbit"
          />
        </div>
        
        <div className="form-group">
          <label>Publisher</label>
          <input
            type="text"
            name="publisher"
            value={filters.publisher}
            onChange={handleInputChange}
            placeholder="e.g., Microsoft"
          />
        </div>
        
        <div className="form-group">
          <label>Year From</label>
          <input
            type="number"
            name="year_min"
            value={filters.year_min}
            onChange={handleInputChange}
            placeholder="1990"
          />
        </div>
        
        <div className="form-group">
          <label>Year To</label>
          <input
            type="number"
            name="year_max"
            value={filters.year_max}
            onChange={handleInputChange}
            placeholder="2025"
          />
        </div>
        
        <div className="form-group">
          <label>Format</label>
          <select name="format" value={filters.format} onChange={handleInputChange}>
            <option value="">All Formats</option>
            <option value="Paperback">Paperback</option>
            <option value="Hardcover">Hardcover</option>
            <option value="Mass Market Paperback">Mass Market Paperback</option>
            <option value="Audio CD">Audio CD</option>
          </select>
        </div>
      </div>
      
      <button 
        className="btn btn-primary" 
        onClick={handleSearch}
        disabled={loading}
      >
        {loading ? 'Searching...' : 'Search'}
      </button>
      
      {loading && (
        <div className="loading">
          <div className="spinner"></div>
          <p>Searching database...</p>
        </div>
      )}
      
      {!loading && searched && (
        <div className="results-section">
          <div className="results-header">
            <div className="results-count">
              {results.length} book{results.length !== 1 ? 's' : ''} found
            </div>
          </div>
          
          {results.length === 0 ? (
            <div className="empty-state">
              <div className="empty-state-icon">📚</div>
              <p>No books found matching your criteria</p>
            </div>
          ) : (
            results.map(book => (
              <div key={book.edition_id} className="book-card">
                <h3>{book.title}</h3>
                {book.subtitle && <p className="book-subtitle">{book.subtitle}</p>}
                
                <div className="book-details">
                  {book.publish_year && (
                    <div className="book-detail-item">
                      <span className="book-detail-label">Year:</span>
                      <span>{book.publish_year}</span>
                    </div>
                  )}
                  {book.physical_format && (
                    <div className="book-detail-item">
                      <span className="book-detail-label">Format:</span>
                      <span>{book.physical_format}</span>
                    </div>
                  )}
                  {book.number_of_pages && (
                    <div className="book-detail-item">
                      <span className="book-detail-label">Pages:</span>
                      <span>{book.number_of_pages}</span>
                    </div>
                  )}
                </div>
                
                {book.publishers && book.publishers.length > 0 && (
                  <div className="book-publishers">
                    <strong>Publishers:</strong> {book.publishers.join(', ')}
                  </div>
                )}
                
                {book.isbns && book.isbns.length > 0 && (
                  <div className="book-isbns">
                    <strong>ISBNs:</strong> {book.isbns.join(', ')}
                  </div>
                )}
              </div>
            ))
          )}
        </div>
      )}
    </div>
  );
}

export default SearchTab;