
import React, { useState, useEffect } from 'react';
import axios from 'axios';

const API_BASE = 'http://136.112.125.182:5001/api';

function SubjectsTab() {
  const [subjects, setSubjects] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadSubjects();
  }, []);

  const loadSubjects = async () => {
    setLoading(true);
    try {
      const response = await axios.get(`${API_BASE}/analytics/subjects?limit=30`);
      setSubjects(response.data.subjects || []);
    } catch (error) {
      console.error('Error loading subjects:', error);
    }
    setLoading(false);
  };

  if (loading) {
    return (
      <div className="tab-content">
        <div className="loading">
          <div className="spinner"></div>
          <p>Loading subject analytics...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="tab-content">
      <h2>📑 Subject & Genre Analytics</h2>
      <p style={{ marginBottom: '1.5rem', color: '#718096' }}>
        Most popular subjects and genres in our database
      </p>

      {subjects.length > 0 && (
        <div className="stats-grid">
          <div className="stat-card">
            <h3>Most Popular Subject</h3>
            <div className="stat-value" style={{ fontSize: '1.2rem' }}>
              {subjects[0].subject}
            </div>
          </div>
          <div className="stat-card">
            <h3>Books in That Subject</h3>
            <div className="stat-value">{subjects[0].edition_count}</div>
          </div>
          <div className="stat-card">
            <h3>Total Subjects</h3>
            <div className="stat-value">{subjects.length}</div>
          </div>
        </div>
      )}

      <table className="data-table">
        <thead>
          <tr>
            <th>Rank</th>
            <th>Subject / Genre</th>
            <th>Editions</th>
            <th>Unique Works</th>
            <th>Avg Pages</th>
            <th>Year Range</th>
          </tr>
        </thead>
        <tbody>
          {subjects.map((subject, index) => (
            <tr key={subject.subject_id}>
              <td><strong>#{index + 1}</strong></td>
              <td>{subject.subject}</td>
              <td>{subject.edition_count.toLocaleString()}</td>
              <td>{subject.work_count.toLocaleString()}</td>
              <td>{subject.avg_pages || 'N/A'}</td>
              <td>{subject.earliest_year} - {subject.latest_year}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export default SubjectsTab;