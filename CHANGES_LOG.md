# Development Changes Log (Nov 29, 2025)

This document tracks all changes made during development that may not be obvious from the code files alone.

## Database Schema Changes ✅

### Added Tables (already in schema.sql):
- `author` - 14.7M author records
- `work_author` - 11.6M work-author relationships
- `rating` - 140K user ratings
- `reading_log` - 2.8M reading shelf entries

## Index Optimization ✅

### Original State: 40 indexes (excessive)
### Optimized to: 24 indexes

### Indexes Dropped (16 total):
```sql
DROP INDEX idx_publisher_name;        -- Duplicate of UNIQUE constraint
DROP INDEX idx_subject_name;          -- Duplicate of UNIQUE constraint
DROP INDEX idx_edition_physical_format;  -- Covered by composite index
DROP INDEX idx_rating_edition;        -- Rarely used
DROP INDEX idx_rating_work_date;      -- Composite rarely needed
DROP INDEX idx_readlog_edition;       -- Rarely used
DROP INDEX idx_readlog_date;          -- Covered by composite
DROP INDEX idx_el_language;           -- Rarely query by language alone
DROP INDEX idx_edition_title;         -- Full-text not needed for 10K records
DROP INDEX idx_edition_year_format;   -- Composite rarely used together
DROP INDEX idx_ep_publisher;          -- Reverse lookup rarely needed
DROP INDEX idx_es_subject;            -- Reverse lookup rarely needed
DROP INDEX idx_el_edition;            -- Rarely used
DROP INDEX idx_isbn_edition;          -- Reverse lookup available via isbn_value
DROP INDEX idx_rating_date;           -- Rarely query by date alone
DROP INDEX idx_readlog_shelf_date;    -- Covered by work_shelf index
```

### Remaining 24 Essential Indexes:
See `database/optimized_indexes.sql`

**Rationale:** Removed redundant indexes to improve INSERT performance while maintaining query speed.

## Data Import Process

### Import Order:
1. **Editions** (10,000 records)
```bash
   python3 scripts/importer.py data/subset_editions.txt 10000
```

2. **Authors & Work Links** (14.7M authors, 11.6M links)
```bash
   python3 scripts/populate_work_author.py data/subset_authors.txt
```

3. **Ratings** (140K records)
```bash
   python3 scripts/import_community_data.py ratings data/ol_dump_ratings_latest.txt
```

4. **Reading Logs** (2.8M records)
```bash
   python3 scripts/import_community_data.py readlog data/ol_dump_reading_log_latest.txt
```

5. **Create Materialized Views**
```bash
   psql openlibrary -f database/setup_materialized_views.sql
```

## API Optimizations

### Feature 3 (Analytics) - Added Line Graph:
- Added `by_year` query to return year-by-year publication data
- Fixed format case-sensitivity: `INITCAP(TRIM(physical_format))`

### Feature 5 (Community) - Multi-Step Query Optimization:
**Problem:** Complex JOINs caused PostgreSQL disk overflow (90+ seconds, temp file error)

**Solution:** Split into 3 fast queries:
1. Get trending works (simple aggregation)
2. Get ratings for ONLY those works
3. Get reads for ONLY those works
4. Combine in Python

**Result:** Query time reduced from 90s → <1s

### Bug Fixes:
- CommunityTab.js: Changed `book.read_count` → `book.reads || 0`
- Trending API: Changed `add_count` → `additions`

## Connection Pooling Implementation

**File:** `scripts/db_connection.py`

**Changes:**
- Added `psycopg2.pool.SimpleConnectionPool`
- Pool size: 1-20 connections
- Connections reused instead of created per request

**Benefit:** 5-10x faster API responses

## Materialized Views (Feature 4)

**File:** `database/setup_materialized_views.sql`

**Created Views:**
1. `author_pairs` - Pre-computed author collaborations (~450K pairs)
2. `collaborative_authors` - Author statistics (~250K authors)

**Why:** Self-joins on 11.6M work_author records too slow (30+ seconds)
**Result:** Query time <100ms

## Frontend Changes

### Active Components:
- SearchTab.js (Feature 1) ✅
- ISBNTab.js (Feature 2) ✅
- AnalyticsTab.js (Feature 3) ✅ - Added line graph sub-tabs
- Authortab.js (Feature 4) ✅
- Communitytab.js (Feature 5) ✅ - Fixed field names

### Deprecated Components (can delete):
- FormatsTab.js (old analytics version)
- PublishersTab.js (old analytics version)
- RecommenderTab.js (unused feature)
- SubjectsTab.js (unused feature)

## Known Issues & Solutions

### Issue 1: Duplicate Format Names
**Problem:** "Paperback" and "paperback" treated as different
**Solution:** Use `INITCAP(TRIM(physical_format))` in GROUP BY

### Issue 2: PostgreSQL Disk Space Error
**Problem:** Complex JOINs created temp files > 14GB
**Solution:** Multi-step queries instead of single complex JOIN

### Issue 3: Empty "Reads" Field in UI
**Problem:** API returned `reads` but frontend expected `read_count`
**Solution:** Updated CommunityTab.js line 238

## Database Statistics (Current)
```sql
SELECT 'Editions' as table_name, COUNT(*) FROM edition           -- 10,000
UNION ALL SELECT 'Works', COUNT(*) FROM work                      -- 10,913,872
UNION ALL SELECT 'Authors', COUNT(*) FROM author                  -- 14,749,251
UNION ALL SELECT 'Work-Author Links', COUNT(*) FROM work_author   -- 11,658,093
UNION ALL SELECT 'Ratings', COUNT(*) FROM rating                  -- 140,668
UNION ALL SELECT 'Reading Logs', COUNT(*) FROM reading_log        -- 2,853,684
UNION ALL SELECT 'Indexes', COUNT(*) FROM pg_indexes WHERE schemaname = 'public';  -- 24
```

## Performance Metrics

### Before Optimization:
- 40 indexes
- Complex queries: 90+ seconds (failed)
- API response: 100-150ms
- No connection pooling

### After Optimization:
- 24 indexes (40% reduction)
- Complex queries: <1 second
- API response: 20-30ms
- Connection pooling enabled

## Files Created/Modified

### New Files:
1. `database/setup_materialized_views.sql` - Materialized views for Feature 4
2. `database/optimized_indexes.sql` - Documentation of final 24 indexes
3. `SETUP_GUIDE.md` - Complete setup instructions
4. `README.md` - Project overview
5. `CHANGES_LOG.md` - This file

### Modified Files:
1. `scripts/db_connection.py` - Added connection pooling
2. `scripts/api.py` - Added by_year, fixed format query, optimized community queries
3. `frontend/src/components/AnalyticsTab.js` - Added line graph, sub-tabs
4. `frontend/src/components/CommunityTab.js` - Fixed field name bugs

## Database Techniques Demonstrated

1. ✅ Schema Normalization (3NF)
2. ✅ Strategic Index Reduction (40→24)
3. ✅ Query Optimization (multi-step queries)
4. ✅ Materialized Views (pre-computed results)
5. ✅ Connection Pooling (application optimization)
6. ✅ Expression-based queries (INITCAP for normalization)
7. ✅ Array Aggregation (publishers, ISBNs, subjects)
8. ✅ Complex Multi-table JOINs (5+ tables)
9. ✅ Window Functions (percentages, rankings)
10. ✅ Temporal Queries (date arithmetic, trending analysis)
