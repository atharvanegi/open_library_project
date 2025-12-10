import React, { useState, useEffect } from 'react';
import axios from 'axios';

const API_BASE = 'http://136.112.125.182:5001/api';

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
          <p>Loading analytics...</p>
        </div>
      </div>
    );
  }

  if (!analytics || !analytics.by_decade || analytics.by_decade.length === 0) {
    return (
      <div className="tab-content">
        <div className="error-message">No analytics data available.</div>
      </div>
    );
  }

  const maxDecadeCount = Math.max(...analytics.by_decade.map(d => d.count));

  return (
    <div className="tab-content">
      <h2>📊 Analytics Dashboard</h2>
      <p style={{ marginBottom: '1.5rem', color: '#718096' }}>
        Publishing trends from {analytics.year_stats?.total_books?.toLocaleString()} books
      </p>

      {/* Overview Stats */}
      <div className="stats-grid">
        <div className="stat-card" style={{ background: 'linear-gradient(135deg, #4b9bfdff 0%, #3182ce 100%)' }}>
          <h3>Publication Span</h3>
          <div className="stat-value" style={{ fontSize: '1.5rem' }}>
            {analytics.year_stats?.earliest_year} - {analytics.year_stats?.latest_year}
          </div>
          <p style={{ marginTop: '0.5rem', fontSize: '0.9rem', opacity: 0.9 }}>
            {analytics.year_stats?.latest_year - analytics.year_stats?.earliest_year} years
          </p>
        </div>
        <div className="stat-card" style={{ background: 'linear-gradient(135deg, #4b9bfdff 0%, #3182ce 100%)' }}>
          <h3>Active Years</h3>
          <div className="stat-value">{analytics.year_stats?.unique_years}</div>
          <p style={{ marginTop: '0.5rem', fontSize: '0.9rem', opacity: 0.9 }}>
            Years with publications
          </p>
        </div>
        <div className="stat-card" style={{ background: 'linear-gradient(135deg, #4b9bfdff 0%, #3182ce 100%)' }}>
          <h3>Total Analyzed</h3>
          <div className="stat-value">{analytics.year_stats?.total_books?.toLocaleString()}</div>
          <p style={{ marginTop: '0.5rem', fontSize: '0.9rem', opacity: 0.9 }}>
            Books with year data
          </p>
        </div>
        <div className="stat-card" style={{ background: 'linear-gradient(135deg, #4b9bfdff 0%, #3182ce 100%)' }}>
          <h3>Peak Decade</h3>
          <div className="stat-value" style={{ fontSize: '1.8rem' }}>
            {analytics.by_decade.reduce((max, d) => 
              d.count > max.count ? d : max
            ).decade}s
          </div>
          <p style={{ marginTop: '0.5rem', fontSize: '0.9rem', opacity: 0.9 }}>
            {analytics.by_decade.reduce((max, d) => 
              d.count > max.count ? d : max
            ).count.toLocaleString()} books
          </p>
        </div>
      </div>

      {/* Publications by Decade - Bar Chart */}
      <div style={{ marginTop: '3rem' }}>
        <h3 style={{ marginBottom: '1.5rem', color: '#2d3748' }}>
          📈 Publications Over Time (By Decade)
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
                    background: 'linear-gradient(135deg, #4b9bfdff 0%, #3182ce 100%)',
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

      {/* Key Insights */}
      <div style={{ marginTop: '3rem' }}>
        <h3 style={{ marginBottom: '1.5rem', color: '#2d3748' }}>
          💡 Key Insights
        </h3>
        <div style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))',
          gap: '1rem'
        }}>
          <div style={{
            background: 'linear-gradient(135deg, #4b9bfdff 0%, #3182ce 100%)',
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
            background: 'linear-gradient(135deg, #4b9bfdff 0%, #2c5aa0 100%)',
            color: 'white',
            padding: '1.5rem',
            borderRadius: '12px'
          }}>
            <h4 style={{ fontSize: '1rem', marginBottom: '0.5rem', opacity: 0.9 }}>
              Publishing Explosion
            </h4>
            <div style={{ fontSize: '2rem', fontWeight: '700' }}>
              26x Growth
            </div>
            <p style={{ marginTop: '0.5rem', fontSize: '0.9rem', opacity: 0.9 }}>
              From 1900s (655K) to 2010s (11.5M)
            </p>
          </div>

          <div style={{
            background: 'linear-gradient(135deg, #4b9bfdff 0%, #1e40af 100%)',
            color: 'white',
            padding: '1.5rem',
            borderRadius: '12px'
          }}>
            <h4 style={{ fontSize: '1rem', marginBottom: '0.5rem', opacity: 0.9 }}>
              Time Span
            </h4>
            <div style={{ fontSize: '2rem', fontWeight: '700' }}>
              {analytics.year_stats?.unique_years} Years
            </div>
            <p style={{ marginTop: '0.5rem', fontSize: '0.9rem', opacity: 0.9 }}>
              From {analytics.year_stats?.earliest_year} to {analytics.year_stats?.latest_year}
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}

export default AnalyticsTab;