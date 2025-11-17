import React, { useState, useEffect } from 'react';
import axios from 'axios';

const API_BASE = 'http://localhost:5001/api';

function AnalyticsTab() {
  const [analytics, setAnalytics] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadAnalytics();
  }, []);

  const loadAnalytics = async () => {
    setLoading(true);
    try {
      const response = await axios.get(`${API_BASE}/analytics/advanced`);
      setAnalytics(response.data);
    } catch (error) {
      console.error('Error loading analytics:', error);
    }
    setLoading(false);
  };

  if (loading) {
    return (
      <div className="tab-content">
        <div className="loading">
          <div className="spinner"></div>
          <p>Loading advanced analytics...</p>
        </div>
      </div>
    );
  }

  if (!analytics || !analytics.by_decade || analytics.by_decade.length === 0) {
    return (
      <div className="tab-content">
        <div className="error-message">No analytics data available. Please ensure editions with year data are imported.</div>
      </div>
    );
  }

  const maxDecadeCount = Math.max(...analytics.by_decade.map(d => d.count));

  return (
    <div className="tab-content">
      <h2>ðŸ“Š Advanced Analytics Dashboard</h2>
      <p style={{ marginBottom: '1.5rem', color: '#718096' }}>
        Deep insights into publishing trends, correlations, and patterns
      </p>

      {/* Overview Stats */}
      <div className="stats-grid">
        <div className="stat-card">
          <h3>Publication Span</h3>
          <div className="stat-value" style={{ fontSize: '1.5rem' }}>
            {analytics.year_stats.earliest_year} - {analytics.year_stats.latest_year}
          </div>
          <p style={{ marginTop: '0.5rem', fontSize: '0.9rem', opacity: 0.9 }}>
            {analytics.year_stats.latest_year - analytics.year_stats.earliest_year} years
          </p>
        </div>
        <div className="stat-card">
          <h3>Active Years</h3>
          <div className="stat-value">{analytics.year_stats.unique_years}</div>
          <p style={{ marginTop: '0.5rem', fontSize: '0.9rem', opacity: 0.9 }}>
            Years with publications
          </p>
        </div>
        <div className="stat-card">
          <h3>Total Analyzed</h3>
          <div className="stat-value">{analytics.year_stats.total_books.toLocaleString()}</div>
          <p style={{ marginTop: '0.5rem', fontSize: '0.9rem', opacity: 0.9 }}>
            Books with year data
          </p>
        </div>
      </div>

      {/* Publications by Decade - Timeline Chart */}
      <div style={{ marginTop: '3rem' }}>
        <h3 style={{ marginBottom: '1.5rem', color: '#2d3748' }}>
          ðŸ“ˆ Publications Over Time (By Decade)
        </h3>
        <div style={{
          background: 'white',
          border: '2px solid #e2e8f0',
          borderRadius: '12px',
          padding: '2rem'
        }}>
          {analytics.by_decade.map(decade => {
            const percentage = (decade.count / maxDecadeCount) * 100;
            return (
              <div key={decade.decade} style={{ marginBottom: '1.5rem' }}>
                <div style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  marginBottom: '0.5rem',
                  fontSize: '0.95rem',
                  fontWeight: '600',
                  color: '#2d3748'
                }}>
                  <span>{decade.decade}s</span>
                  <span>{decade.count.toLocaleString()} books</span>
                </div>
                <div style={{
                  background: '#e2e8f0',
                  height: '32px',
                  borderRadius: '8px',
                  overflow: 'hidden',
                  position: 'relative'
                }}>
                  <div style={{
                    background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                    height: '100%',
                    width: `${percentage}%`,
                    transition: 'width 0.5s ease',
                    display: 'flex',
                    alignItems: 'center',
                    paddingLeft: '1rem',
                    color: 'white',
                    fontSize: '0.85rem',
                    fontWeight: '600'
                  }}>
                    {percentage > 15 && `${percentage.toFixed(0)}%`}
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Publisher-Subject Correlations */}
      <div style={{ marginTop: '3rem' }}>
        <h3 style={{ marginBottom: '1.5rem', color: '#2d3748' }}>
          ðŸ”— Publisher-Subject Specializations
        </h3>
        <p style={{ marginBottom: '1rem', color: '#718096', fontSize: '0.95rem' }}>
          Which publishers focus on which subjects
        </p>
        
        <table className="data-table">
          <thead>
            <tr>
              <th>Rank</th>
              <th>Publisher</th>
              <th>Subject Focus</th>
              <th>Books</th>
              <th>Specialization</th>
            </tr>
          </thead>
          <tbody>
            {analytics.publisher_subjects.map((item, index) => (
              <tr key={index}>
                <td><strong>#{index + 1}</strong></td>
                <td>{item.publisher}</td>
                <td><strong>{item.subject}</strong></td>
                <td>{item.books}</td>
                <td>
                  <div style={{
                    display: 'inline-block',
                    padding: '0.25rem 0.75rem',
                    background: index < 3 ? 
                      'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' : 
                      '#e2e8f0',
                    color: index < 3 ? 'white' : '#4a5568',
                    borderRadius: '12px',
                    fontSize: '0.85rem',
                    fontWeight: '600'
                  }}>
                    {index < 3 ? 'â­ Top Specialist' : 'Specialist'}
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Format Quality Metrics */}
      <div style={{ marginTop: '3rem' }}>
        <h3 style={{ marginBottom: '1.5rem', color: '#2d3748' }}>
          ðŸ“ Format Quality Analysis
        </h3>
        <p style={{ marginBottom: '1rem', color: '#718096', fontSize: '0.95rem' }}>
          Average book length by physical format
        </p>

        <div style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))',
          gap: '1rem'
        }}>
          {analytics.format_metrics.map((format, index) => (
            <div key={index} style={{
              background: 'white',
              border: '2px solid #e2e8f0',
              borderRadius: '12px',
              padding: '1.5rem',
              transition: 'all 0.3s ease'
            }}
            onMouseEnter={(e) => {
              e.currentTarget.style.borderColor = '#667eea';
              e.currentTarget.style.transform = 'translateY(-4px)';
              e.currentTarget.style.boxShadow = '0 8px 16px rgba(102, 126, 234, 0.15)';
            }}
            onMouseLeave={(e) => {
              e.currentTarget.style.borderColor = '#e2e8f0';
              e.currentTarget.style.transform = 'translateY(0)';
              e.currentTarget.style.boxShadow = 'none';
            }}>
              <h4 style={{ 
                color: '#2d3748', 
                marginBottom: '1rem',
                fontSize: '1.1rem',
                minHeight: '2.5rem',
                display: 'flex',
                alignItems: 'center'
              }}>
                {format.physical_format}
              </h4>
              
              <div style={{ 
                fontSize: '2rem', 
                fontWeight: '700',
                color: '#667eea',
                marginBottom: '0.5rem'
              }}>
                {format.avg_pages}
              </div>
              <div style={{ fontSize: '0.9rem', color: '#718096', marginBottom: '1rem' }}>
                average pages
              </div>

              <div style={{
                paddingTop: '1rem',
                borderTop: '1px solid #e2e8f0',
                fontSize: '0.85rem',
                color: '#718096'
              }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.25rem' }}>
                  <span>Range:</span>
                  <strong>{format.min_pages} - {format.max_pages}</strong>
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                  <span>Books:</span>
                  <strong>{format.count.toLocaleString()}</strong>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Key Insights */}
      <div style={{ marginTop: '3rem' }}>
        <h3 style={{ marginBottom: '1.5rem', color: '#2d3748' }}>
          ðŸ’¡ Key Insights
        </h3>
        <div style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))',
          gap: '1rem'
        }}>
          <div style={{
            background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
            color: 'white',
            padding: '1.5rem',
            borderRadius: '12px'
          }}>
            <h4 style={{ fontSize: '1rem', marginBottom: '0.5rem', opacity: 0.9 }}>
              Peak Publishing Decade
            </h4>
            <div style={{ fontSize: '2rem', fontWeight: '700' }}>
              {analytics.by_decade.reduce((max, d) => 
                d.count > max.count ? d : max
              ).decade}s
            </div>
            <p style={{ marginTop: '0.5rem', fontSize: '0.9rem', opacity: 0.9 }}>
              {analytics.by_decade.reduce((max, d) => 
                d.count > max.count ? d : max
              ).count.toLocaleString()} books published
            </p>
          </div>

          <div style={{
            background: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)',
            color: 'white',
            padding: '1.5rem',
            borderRadius: '12px'
          }}>
            <h4 style={{ fontSize: '1rem', marginBottom: '0.5rem', opacity: 0.9 }}>
              Most Common Format
            </h4>
            <div style={{ fontSize: '1.5rem', fontWeight: '700' }}>
              {analytics.format_metrics[0]?.physical_format}
            </div>
            <p style={{ marginTop: '0.5rem', fontSize: '0.9rem', opacity: 0.9 }}>
              Avg {analytics.format_metrics[0]?.avg_pages} pages
            </p>
          </div>

          <div style={{
            background: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)',
            color: 'white',
            padding: '1.5rem',
            borderRadius: '12px'
          }}>
            <h4 style={{ fontSize: '1rem', marginBottom: '0.5rem', opacity: 0.9 }}>
              Top Specialization
            </h4>
            <div style={{ fontSize: '1.2rem', fontWeight: '700', lineHeight: '1.3' }}>
              {analytics.publisher_subjects[0]?.publisher}
            </div>
            <p style={{ marginTop: '0.5rem', fontSize: '0.9rem', opacity: 0.9 }}>
              in {analytics.publisher_subjects[0]?.subject}
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}

export default AnalyticsTab;