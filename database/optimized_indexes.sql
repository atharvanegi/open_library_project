-- File: database/optimized_indexes.sql
-- Documentation of Optimized Indexes (24 total)
-- These are the ESSENTIAL indexes after optimization (reduced from 40)

-- ============================================================
-- PRIMARY KEY INDEXES (10) - Auto-created, cannot drop
-- ============================================================

-- author_pkey                 - author(author_id)
-- edition_pkey                - edition(edition_id)
-- isbn_pkey                   - isbn(isbn_id)
-- language_pkey               - language(language_code)
-- publisher_pkey              - publisher(publisher_id)
-- rating_pkey                 - rating(rating_id)
-- reading_log_pkey            - reading_log(log_id)
-- subject_pkey                - subject(subject_id)
-- work_pkey                   - work(work_id)
-- work_author_pkey            - work_author(work_id, author_id)

-- ============================================================
-- UNIQUE CONSTRAINT INDEXES (4) - Enforce data integrity
-- ============================================================

-- author_author_key_key       - author(author_key) UNIQUE
-- publisher_name_key          - publisher(name) UNIQUE
-- subject_name_key            - subject(name) UNIQUE
-- idx_isbn_value              - isbn(isbn_value) UNIQUE

-- ============================================================
-- FOREIGN KEY INDEXES (7) - Speed up JOINs
-- ============================================================

-- Edition table
CREATE INDEX IF NOT EXISTS idx_edition_work_id 
ON edition(work_id);
-- Used in: Work-based queries, edition grouping (Feature 2)

CREATE INDEX IF NOT EXISTS idx_edition_publish_year 
ON edition(publish_year);
-- Used in: Year filtering (Feature 1, 3), analytics

-- Junction tables
CREATE INDEX IF NOT EXISTS idx_ep_edition 
ON edition_publisher(edition_id);
-- Used in: Publisher lookups (Feature 3)

CREATE INDEX IF NOT EXISTS idx_es_edition 
ON edition_subject(edition_id);
-- Used in: Subject lookups, analytics

-- Community tables
CREATE INDEX IF NOT EXISTS idx_rating_work 
ON rating(work_id, rating);
-- Used in: Rating queries (Feature 5), underrated gems

CREATE INDEX IF NOT EXISTS idx_readlog_work 
ON reading_log(work_id);
-- Used in: Trending books (Feature 5)

CREATE INDEX IF NOT EXISTS idx_readlog_work_shelf 
ON reading_log(work_id, shelf);
-- Used in: Shelf-specific queries (Feature 5)

-- ============================================================
-- COMPOSITE PRIMARY KEYS (3) - Junction tables
-- ============================================================

-- edition_language_pkey       - edition_language(edition_id, language_code)
-- edition_publisher_pkey      - edition_publisher(edition_id, publisher_id)
-- edition_subject_pkey        - edition_subject(edition_id, subject_id)

-- ============================================================
-- TOTAL: 24 INDEXES
-- ============================================================
-- Primary Keys: 10
-- Unique Constraints: 4
-- Foreign Keys: 7
-- Composite Keys: 3
--
-- Optimization: Reduced from 40 indexes (40% reduction)
-- Benefit: Faster INSERTs, same query performance

-- ============================================================
-- INDEXES THAT WERE DROPPED (16)
-- ============================================================
-- These were redundant or rarely used:
--
-- DROP INDEX idx_publisher_name;        -- Duplicate of UNIQUE constraint
-- DROP INDEX idx_subject_name;          -- Duplicate of UNIQUE constraint
-- DROP INDEX idx_edition_physical_format;  -- Rarely used alone
-- DROP INDEX idx_rating_edition;        -- Partial index, rarely used
-- DROP INDEX idx_rating_work_date;      -- Composite rarely needed
-- DROP INDEX idx_readlog_edition;       -- Partial index, rarely used
-- DROP INDEX idx_readlog_date;          -- Covered by composite
-- DROP INDEX idx_el_language;           -- Rarely query by language
-- DROP INDEX idx_edition_title;         -- ILIKE sufficient for 10K records
-- DROP INDEX idx_edition_year_format;   -- Composite rarely used
-- DROP INDEX idx_ep_publisher;          -- Reverse lookup not needed
-- DROP INDEX idx_es_subject;            -- Reverse lookup not needed
-- DROP INDEX idx_el_edition;            -- Rarely used
-- DROP INDEX idx_isbn_edition;          -- isbn_value index sufficient
-- DROP INDEX idx_rating_date;           -- Rarely query by date alone
-- DROP INDEX idx_readlog_shelf_date;    -- work_shelf index sufficient

-- ============================================================
-- VERIFICATION QUERIES
-- ============================================================

-- List all indexes
SELECT 
    tablename,
    indexname,
    pg_size_pretty(pg_relation_size(indexname::regclass)) as size
FROM pg_indexes
WHERE schemaname = 'public'
ORDER BY tablename, indexname;

-- Count indexes per table
SELECT 
    tablename,
    COUNT(*) as index_count
FROM pg_indexes
WHERE schemaname = 'public'
GROUP BY tablename
ORDER BY index_count DESC;

-- Total index size
SELECT 
    pg_size_pretty(SUM(pg_relation_size(indexname::regclass))) as total_index_size
FROM pg_indexes
WHERE schemaname = 'public';
