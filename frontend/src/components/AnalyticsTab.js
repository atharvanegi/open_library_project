import React, { useState, useEffect } from 'react';
import axios from 'axios';

const API_BASE = 'http://localhost:5001/api';

function AnalyticsTab() {
  const [analytics, setAnalytics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [activeView, setActiveView] = useState('overview');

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

  const formatNumber = (num) => {
    if (num >= 1000000) {
      return (num / 1000000).toFixed(1) + 'M';
    } else if (num >= 1000) {
      return (num / 1000).toFixed(1) + 'K';
    }
    return num;
  };

  if (loading) {
    return (
      <div className="tab-content">
        <div className="loading">
          <div className="spinner"></div>
          <p>Loading analytics...</p>
        </div>
      </div>
    );
  }

  if (!analytics || !analytics.by_decade || analytics.by_decade.length === 0) {
    return (
      <div className="tab-content">
        <div className="error-message">No analytics data available</div>
      </div>
    );
  }

  const maxDecadeCount = Math.max(...analytics.by_decade.map(d => d.count));

  return (
    <div className="tab-content">
      <h2>Analytics Dashboard</h2>
      <p style={{ marginBottom: '1.5rem', color: '#718096' }}>
        Publishing trends and patterns across 125 years
      </p>

      <nav className="tab-nav" style={{ marginBottom: '2rem' }}>
        <button 
          className={activeView === 'overview' ? 'active' : ''}
          onClick={() => setActiveView('overview')}
          style={{
            padding: '0.75rem 1.5rem',
            background: activeView === 'overview' ? '#4b9bfd' : '#e2e8f0',
            color: activeView === 'overview' ? 'white' : '#4a5568',
            border: 'none',
            borderRadius: '8px',
            cursor: 'pointer',
            marginRight: '0.5rem',
            fontWeight: '600'
          }}
        >
          Timeline
        </button>
      </nav>

      {activeView === 'overview' && (
        <div>
          <div className="stats-grid" style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
            gap: '1.5rem',
            marginBottom: '2rem'
          }}>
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
                with publications
              </p>
            </div>
            <div className="stat-card">
              <h3>Books Analyzed</h3>
              <div className="stat-value">{formatNumber(analytics.year_stats.total_books)}</div>
              <p style={{ marginTop: '0.5rem', fontSize: '0.9rem', opacity: 0.9 }}>
                with year data
              </p>
            </div>
            <div className="stat-card">
              <h3>Peak Decade</h3>
              <div className="stat-value" style={{ fontSize: '1.8rem' }}>
                {analytics.by_decade.reduce((max, d) => 
                  d.count > max.count ? d : max
                ).decade}s
              </div>
              <p style={{ marginTop: '0.5rem', fontSize: '0.9rem', opacity: 0.9 }}>
                {formatNumber(analytics.by_decade.reduce((max, d) => 
                  d.count > max.count ? d : max
                ).count)} books
              </p>
            </div>
          </div>

          <div style={{ marginTop: '3rem' }}>
            <h3 style={{ marginBottom: '1.5rem', color: '#2d3748' }}>
              Publications Over Time (By Decade)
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
                      <span>{formatNumber(decade.count)} books</span>
                    </div>
                    <div style={{
                      background: '#e2e8f0',
                      height: '32px',
                      borderRadius: '8px',
                      overflow: 'hidden',
                      position: 'relative'
                    }}>
                      <div style={{
                        background: 'linear-gradient(135deg, #4b9bfd 0%, #357abd 100%)',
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

          <div style={{ marginTop: '3rem' }}>
            <h3 style={{ marginBottom: '1.5rem', color: '#2d3748' }}>
              Key Insights
            </h3>
            <div style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))',
              gap: '1rem'
            }}>
              <div style={{
                background: 'linear-gradient(135deg, #4b9bfd 0%, #357abd 100%)',
                color: 'white',
                padding: '1.5rem',
                borderRadius: '12px'
              }}>
                <h4 style={{ fontSize: '1rem', marginBottom: '0.5rem', opacity: 0.9 }}>
                  Publishing Growth
                </h4>
                <div style={{ fontSize: '2rem', fontWeight: '700' }}>
                  18x
                </div>
                <p style={{ marginTop: '0.5rem', fontSize: '0.9rem', opacity: 0.9 }}>
                  from 1900s to 2010s
                </p>
              </div>

              <div style={{
                background: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)',
                color: 'white',
                padding: '1.5rem',
                borderRadius: '12px'
              }}>
                <h4 style={{ fontSize: '1rem', marginBottom: '0.5rem', opacity: 0.9 }}>
                  Digital Era Boom
                </h4>
                <div style={{ fontSize: '1.5rem', fontWeight: '700', lineHeight: '1.3' }}>
                  2000s-2010s
                </div>
                <p style={{ marginTop: '0.5rem', fontSize: '0.9rem', opacity: 0.9 }}>
                  ~23M books published
                </p>
              </div>

              <div style={{
                background: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)',
                color: 'white',
                padding: '1.5rem',
                borderRadius: '12px'
              }}>
                <h4 style={{ fontSize: '1rem', marginBottom: '0.5rem', opacity: 0.9 }}>
                  Time Span
                </h4>
                <div style={{ fontSize: '2rem', fontWeight: '700' }}>
                  125
                </div>
                <p style={{ marginTop: '0.5rem', fontSize: '0.9rem', opacity: 0.9 }}>
                  years of publishing history
                </p>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default AnalyticsTab;