-- File: database/test_queries.sql
-- Test query performance with indexes

-- Query 1: Find books by title (uses idx_edition_title)
EXPLAIN ANALYZE
SELECT title, publish_year, physical_format
FROM edition
WHERE title ILIKE '%microsoft%'
LIMIT 10;

-- Query 2: Find book by ISBN (uses idx_isbn_value)
EXPLAIN ANALYZE
SELECT e.title, e.publish_year, i.isbn_value
FROM edition e
JOIN isbn i ON e.edition_id = i.edition_id
WHERE i.isbn_value = '9780110330488'
LIMIT 10;

-- Query 3: Books by year range and format (uses idx_edition_year_format)
EXPLAIN ANALYZE
SELECT title, publish_year, physical_format
FROM edition
WHERE publish_year BETWEEN 1990 AND 2000
  AND physical_format = 'Paperback'
LIMIT 10;

-- Query 4: Top publishers (uses idx_ep_publisher)
EXPLAIN ANALYZE
SELECT p.name, COUNT(*) as book_count
FROM publisher p
JOIN edition_publisher ep ON p.publisher_id = ep.publisher_id
GROUP BY p.publisher_id, p.name
ORDER BY book_count DESC
LIMIT 10;

-- Query 5: Books by subject (uses idx_es_subject)
EXPLAIN ANALYZE
SELECT e.title, e.publish_year
FROM edition e
JOIN edition_subject es ON e.edition_id = es.edition_id
JOIN subject s ON es.subject_id = s.subject_id
WHERE s.name = 'Fiction'
LIMIT 10;
