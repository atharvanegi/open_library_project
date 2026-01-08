# Open Library Edition Discovery System

A full-stack web application for searching, analyzing, and visualizing 49.3 million book records from the Open Library dataset.

[![Live Demo](https://img.shields.io/badge/demo-live-success)](http://136.112.125.182:3000)
[![Database](https://img.shields.io/badge/database-PostgreSQL-blue)](https://www.postgresql.org/)
[![Frontend](https://img.shields.io/badge/frontend-React-61dafb)](https://reactjs.org/)
[![Backend](https://img.shields.io/badge/backend-Flask-black)](https://flask.palletsprojects.com/)

## 🎯 Features

### 1. Multi-Criteria Search (20%)
Search across 49 million books with flexible filters:
- Title search with partial matching
- ISBN exact lookup
- Publisher filtering
- Year range (1900-2025)
- Physical format (Hardcover, Paperback, etc.)

**Performance:** <50ms simple queries, <200ms complex multi-filter

### 2. ISBN Lookup & Edition Grouping (15%)
Enter any ISBN to discover:
- The specific edition details
- All other editions of the same work
- Different formats, years, publishers of the same book

**Performance:** <10ms lookup via optimized 3-hop join

### 3. Analytics Dashboard (25%)
Visualize 125 years of publishing trends:
- Publications by decade (1900s-2020s)
- 18x growth from early to modern publishing
- Peak decade identification
- Interactive bar chart visualization

**Performance:** 0.02s (22,000x faster with materialized views)

### 4. Author Collaboration Network (20%)
Discover author partnerships:
- Top author pairs who co-wrote the most books
- Most collaborative authors by unique co-authors
- Collaboration statistics and percentages

**Performance:** <100ms via materialized views (vs 30s+ without)

### 5. Community Reading Trends (20%)
Analyze community behavior:
- Trending books by shelf (Want to Read, Currently Reading, Already Read)
- Underrated gems (high ratings, low reads)
- Time-based filtering (30, 90, 180, 365 days)
- Community statistics (140K ratings, 2.8M reading logs)

**Performance:** <1s via multi-step query decomposition

---

## 🚀 Live Demo

**URL:** http://136.112.125.182:3000

**Test Data:**
- Search: "database", "harry potter", "lord of the rings"
- ISBN: `9783551553492` (Harry Potter - 15 editions)
- Publisher: "O'Reilly", "Penguin", "Microsoft Press"

---

## 🛠️ Tech Stack

### Frontend
- **React.js** - Component-based UI
- **Axios** - API communication
- **CSS3** - Custom styling with gradients

### Backend
- **Flask** - Python web framework
- **psycopg2** - PostgreSQL adapter with connection pooling
- **Flask-CORS** - Cross-origin resource sharing

### Database
- **PostgreSQL 14** - Relational database
- **Size:** 17GB (49.3M editions, 14.7M authors)
- **Indexes:** 24 strategic indexes (reduced from 40)
- **Materialized Views:** 4 views for instant analytics

### Deployment
- **Google Cloud Platform** - e2-standard-8 VM
- **Ubuntu 24** - Operating system
- **Screen** - Process management

---

## 📊 Database Statistics
```
Editions:          49,333,945 rows (8.2GB)
Works:             10,913,872 rows (600MB)
Authors:           14,749,251 rows (2GB)
Work-Author Links: 11,658,093 rows (800MB)
ISBNs:             83,400,000 rows (3GB)
Ratings:              140,668 rows
Reading Logs:       2,853,684 rows
Publishers:           458,932 unique
Subjects:              89,456 unique

Total Database Size: 17GB
```

---

## 📈 Performance Optimizations

### Materialized Views (22,000x Speedup)
```sql
-- Before: 7 minutes 15 seconds
-- After:  0.02 seconds
CREATE MATERIALIZED VIEW analytics_cache AS
SELECT FLOOR(publish_year / 10) * 10 as decade, COUNT(*) as count
FROM edition WHERE publish_year >= 1900
GROUP BY decade ORDER BY decade;
```

### Connection Pooling (5-10x Speedup)
```python
connection_pool = pool.SimpleConnectionPool(
    minconn=1, maxconn=20, **DB_CONFIG
)
```

### Strategic Indexing
- **Reduced from 40 to 24 indexes** (40% fewer)
- **Partial indexes:** `WHERE publish_year IS NOT NULL`
- **Composite indexes:** `(work_id, author_id)`
- **Result:** Faster inserts, same query speed

### Multi-Step Query Decomposition
Complex JOINs causing 90s crashes → 3 separate queries in <1s

---

## 🏗️ Project Structure
```
openlibrary-project/
├── database/
│   ├── schema.sql                    # Database schema (13 tables)
│   ├── create_indexes.sql            # Index definitions
│   ├── setup_materialized_views.sql  # Materialized view setup
│   └── optimized_indexes.sql         # Index documentation
│
├── scripts/
│   ├── api.py                        # Flask API (9 endpoints)
│   ├── db_connection.py              # Connection pooling
│   ├── parser.py                     # Data dump parser
│   ├── importer.py                   # Data import scripts
│   ├── populate_work_author.py       # Author linking
│   └── performance_test.py           # Query performance testing
│
├── frontend/
│   ├── public/                       # Static assets
│   └── src/
│       ├── components/               # 5 feature components
│       │   ├── SearchTab.js
│       │   ├── ISBNTab.js
│       │   ├── AnalyticsTab.js
│       │   ├── Authortab.js
│       │   └── Communitytab.js
│       ├── App.js                    # Main application
│       └── App.css                   # Global styles
│
├── data/                             # Data download instructions
├── API_DOCUMENTATION.md              # API endpoint docs
├── SETUP_GUIDE.md                    # Deployment guide
├── CHANGES_LOG.md                    # Development history
├── requirements.txt                  # Python dependencies
└── README.md                         # This file
```

---

## 🔧 Local Setup Instructions

### Prerequisites
- **PostgreSQL 14+**
- **Python 3.9+**
- **Node.js 16+**
- **50GB+ free disk space** (for data files)

### 1. Clone Repository
```bash
git clone https://github.com/atharvanegi/openlibrary-edition-discovery.git
cd openlibrary-edition-discovery
```

### 2. Database Setup
```bash
# Create database
createdb openlibrary

# Import schema
psql openlibrary < database/schema.sql

# Download data files (see data/README.md)
# Import editions (8 hours for full 49M records)
python3 scripts/importer.py editions data/ol_dump_editions_latest.txt

# Import authors
python3 scripts/importer.py authors data/ol_dump_authors_latest.txt

# Link works to authors
python3 scripts/populate_work_author.py data/ol_dump_works_latest.txt

# Import community data (optional)
python3 scripts/importer.py ratings data/ol_dump_ratings_latest.txt
python3 scripts/importer.py readlogs data/ol_dump_reading-log_latest.txt

# Create indexes (30-45 minutes)
psql openlibrary < database/create_indexes.sql

# Setup materialized views
psql openlibrary < database/setup_materialized_views.sql
```

### 3. Backend Setup
```bash
# Install dependencies
pip install -r requirements.txt

# Update database config in scripts/db_connection.py
# Change 'user' to your PostgreSQL username

# Start API server
python3 scripts/api.py
# Server runs on http://localhost:5001
```

### 4. Frontend Setup
```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm start
# App runs on http://localhost:3000
```

---

## 📡 API Endpoints

### Health Check
```
GET /api/health
```

### Search Books
```
GET /api/search?title=database&year_min=2000&format=Paperback
```

### ISBN Lookup
```
GET /api/isbn/9783551553492
```

### Analytics
```
GET /api/analytics/advanced
GET /api/analytics/publishers?limit=50
```

### Author Collaboration
```
GET /api/author-collaboration
```

### Community Trends
```
GET /api/community/trending?days=365&shelf=Want%20to%20Read
GET /api/community/underrated?limit=30
GET /api/community/stats
```

See `API_DOCUMENTATION.md` for detailed documentation.

---

## Data Files

Data files are **not included** in the repository due to size (50GB+ compressed).

### 
The data can be downloaded from:
https://emory-my.sharepoint.com/:f:/g/personal/lpanch2_emory_edu/IgBg1LmySTcaSb3_Gja32YC8ASEswq71P3QBLlxbhjp6GBo?e=cRrhIJ

OR

Download from Open Library:

```bash
# Editions (12GB compressed, 40GB uncompressed)
wget https://openlibrary.org/data/ol_dump_editions_latest.txt.gz

# Authors (4GB compressed, 15GB uncompressed)
wget https://openlibrary.org/data/ol_dump_authors_latest.txt.gz

# Works (8GB compressed, 28GB uncompressed)
wget https://openlibrary.org/data/ol_dump_works_latest.txt.gz

# Ratings (50MB compressed)
wget https://openlibrary.org/data/ol_dump_ratings_latest.txt.gz

# Reading Logs (200MB compressed)
wget https://openlibrary.org/data/ol_dump_reading-log_latest.txt.gz

# Decompress
gunzip *.gz
```

**Alternative:** Use provided subset files in https://emory-my.sharepoint.com/personal/lpanch2_emory_edu/_layouts/15/onedrive.aspx?id=%2Fpersonal%2Flpanch2%5Femory%5Fedu%2FDocuments%2FDocuments%2FEmory%20Research%2FDataBase%2Fproject%2Fsubset&viewid=382c8bc4%2D976a%2D4be8%2Daa16%2D807bf20f61e9&ga=1 for quick testing (10K records).

---

## Testing
```bash
# Test database connection
python3 scripts/db_connection.py

# Test API endpoints
python3 scripts/performance_test.py

# Test parser
python3 scripts/test_parser.py data/subset_editions.txt 100
```

---

## Documentation

- **API_DOCUMENTATION.md** - Complete API reference with examples
- **SETUP_GUIDE.md** - Detailed deployment instructions
- **CHANGES_LOG.md** - Development history and optimizations
- **data/README.md** - Data download instructions

---

## Academic Context

This project was developed for CS 554 Database Systems at Emory University (Fall 2025). It demonstrates:

- Database normalization (3NF)
- Query optimization techniques
- Indexing strategies
- Materialized views for performance
- Connection pooling
- Full-stack web development
- Large-scale data processing (50GB+)

---

## Team

**Atharva Negi** 

**Lovely Yeswanth Panchumarthi**  

---

## License

Educational project for CS 554 Database Systems.  
Dataset from [Open Library](https://openlibrary.org/) under Open Data Commons.

---

## Acknowledgments

- **Open Library** for providing the dataset
- **Emory University CS 554** course staff
- **PostgreSQL Community** for excellent documentation

---

## Contact

For questions about this project:
- **GitHub Issues:** https://github.com/atharvanegi/openlibrary-edition-discovery/issues
- **Live Demo:** http://136.112.125.182:3000

---
## Project Proposal

https://drive.google.com/file/d/1ppuCHvsiCSD1Lwwd43NmaSVvO0bTqYgl/view?usp=sharing

## Project Report

https://drive.google.com/file/d/12lva_PizPQBUL2vCAYtmaFJ_k5ZWpNp_/view?usp=sharing

**⭐ If you find this project interesting, please star the repository!**
