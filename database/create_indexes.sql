
-- Edition (3)
CREATE INDEX IF NOT EXISTS idx_edition_work_id ON edition(work_id);
CREATE INDEX IF NOT EXISTS idx_edition_title ON edition(title);
CREATE INDEX IF NOT EXISTS idx_edition_publish_year ON edition(publish_year) WHERE publish_year IS NOT NULL;

-- ISBN (2)
CREATE UNIQUE INDEX IF NOT EXISTS idx_isbn_value ON isbn(isbn_value);
CREATE INDEX IF NOT EXISTS idx_isbn_edition ON isbn(edition_id);

-- Publisher (2)
CREATE INDEX IF NOT EXISTS idx_publisher_name ON publisher(name);
CREATE INDEX IF NOT EXISTS idx_ep_publisher ON edition_publisher(publisher_id);

-- Subject (1)
CREATE INDEX IF NOT EXISTS idx_subject_name ON subject(name);

-- Community (2)
CREATE INDEX IF NOT EXISTS idx_rating_work ON rating(work_id, rating);
CREATE INDEX IF NOT EXISTS idx_readlog_work_shelf ON reading_log(work_id, shelf);

-- Update stats
ANALYZE;
