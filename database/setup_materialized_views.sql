
-- Materialized Views for Author Collaboration Feature
-- Creates pre-computed views for fast author collaboration queries
-- Run this after importing authors and work_author data

-- ============================================================
-- DROP EXISTING VIEWS (if they exist)
-- ============================================================

DROP MATERIALIZED VIEW IF EXISTS collaborative_authors CASCADE;
DROP MATERIALIZED VIEW IF EXISTS author_pairs CASCADE;

-- ============================================================
-- MATERIALIZED VIEW 1: AUTHOR PAIRS
-- ============================================================


CREATE MATERIALIZED VIEW author_pairs AS
SELECT 
    wa1.author_id as author1_id,
    a1.name as author1_name,
    wa2.author_id as author2_id,
    a2.name as author2_name,
    COUNT(DISTINCT wa1.work_id) as shared_works
FROM work_author wa1
JOIN work_author wa2 
    ON wa1.work_id = wa2.work_id 
    AND wa1.author_id < wa2.author_id  -- Avoid duplicate pairs (A,B) and (B,A)
JOIN author a1 ON wa1.author_id = a1.author_id
JOIN author a2 ON wa2.author_id = a2.author_id
WHERE a1.name NOT LIKE 'Author OL%'      -- Exclude placeholder names
  AND a2.name NOT LIKE 'Author OL%'      -- Exclude placeholder names
GROUP BY wa1.author_id, a1.name, wa2.author_id, a2.name
HAVING COUNT(DISTINCT wa1.work_id) >= 3  -- Only pairs with 3+ books together
ORDER BY shared_works DESC;

-- Index for fast sorting by shared works
CREATE INDEX idx_author_pairs_shared 
ON author_pairs(shared_works DESC);

-- ============================================================
-- MATERIALIZED VIEW 2: COLLABORATIVE AUTHORS
-- ============================================================


CREATE MATERIALIZED VIEW collaborative_authors AS
WITH author_totals AS (
    SELECT author_id, COUNT(*) as total_works
    FROM work_author
    GROUP BY author_id
)
SELECT 
    a.author_id,
    a.name,
    COUNT(DISTINCT wa2.author_id) as unique_collaborators,
    COUNT(DISTINCT wa.work_id) as collaborative_works,
    at.total_works
FROM author a
JOIN work_author wa ON a.author_id = wa.author_id
JOIN work_author wa2 
    ON wa.work_id = wa2.work_id 
    AND wa.author_id != wa2.author_id  -- Join with other authors on same work
JOIN author_totals at ON a.author_id = at.author_id
WHERE a.name NOT LIKE 'Author OL%'     -- Exclude placeholder names
GROUP BY a.author_id, a.name, at.total_works
HAVING COUNT(DISTINCT wa2.author_id) >= 5  -- Only authors with 5+ collaborators
ORDER BY unique_collaborators DESC;

-- Index for fast sorting by collaborator count
CREATE INDEX idx_collab_authors_count 
ON collaborative_authors(unique_collaborators DESC);

-- ============================================================
-- VERIFICATION QUERIES
-- ============================================================

SELECT 
    'author_pairs' as view_name,
    COUNT(*) as row_count,
    MIN(shared_works) as min_threshold,
    MAX(shared_works) as max_shared_works
FROM author_pairs
UNION ALL
SELECT 
    'collaborative_authors' as view_name,
    COUNT(*) as row_count,
    MIN(unique_collaborators) as min_threshold,
    MAX(unique_collaborators) as max_collaborators
FROM collaborative_authors;

-- Check for any placeholder names (should return 0 rows)
SELECT 'Placeholders in author_pairs' as check_type, COUNT(*) as count
FROM author_pairs 
WHERE author1_name LIKE 'Author OL%' 
   OR author2_name LIKE 'Author OL%'
UNION ALL
SELECT 'Placeholders in collaborative_authors' as check_type, COUNT(*) as count
FROM collaborative_authors 
WHERE name LIKE 'Author OL%';

-- Show top 5 partnerships
SELECT 
    author1_name,
    author2_name,
    shared_works
FROM author_pairs
ORDER BY shared_works DESC
LIMIT 5;

-- Show top 5 most collaborative authors
SELECT 
    name,
    unique_collaborators,
    collaborative_works,
    total_works,
    ROUND(collaborative_works::numeric / NULLIF(total_works, 0) * 100, 1) as collab_percentage
FROM collaborative_authors
ORDER BY unique_collaborators DESC
LIMIT 5;


SELECT 
    'Materialized views created successfully!' as status,
    (SELECT COUNT(*) FROM author_pairs) as author_pairs_count,
    (SELECT COUNT(*) FROM collaborative_authors) as collaborative_authors_count;