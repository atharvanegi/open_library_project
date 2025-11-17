-- File: database/schema.sql
-- Open Library Edition Discovery System - Database Schema

-- Drop tables if they exist (for fresh start)
DROP TABLE IF EXISTS work_author CASCADE;
DROP TABLE IF EXISTS author CASCADE;
DROP TABLE IF EXISTS reading_log CASCADE;
DROP TABLE IF EXISTS rating CASCADE;
DROP TABLE IF EXISTS edition_language CASCADE;
DROP TABLE IF EXISTS edition_subject CASCADE;
DROP TABLE IF EXISTS edition_publisher CASCADE;
DROP TABLE IF EXISTS isbn CASCADE;
DROP TABLE IF EXISTS language CASCADE;
DROP TABLE IF EXISTS subject CASCADE;
DROP TABLE IF EXISTS publisher CASCADE;
DROP TABLE IF EXISTS work CASCADE;
DROP TABLE IF EXISTS edition CASCADE;

-- ============================================================
-- CORE TABLES
-- ============================================================

-- 1. Edition table (main table)
CREATE TABLE edition (
    edition_id VARCHAR(50) PRIMARY KEY,
    work_id VARCHAR(50),
    title VARCHAR(1000) NOT NULL,
    subtitle VARCHAR(500),
    publish_date VARCHAR(100),
    publish_year INTEGER,
    publish_country VARCHAR(10),
    number_of_pages INTEGER,
    physical_format VARCHAR(100),
    edition_name VARCHAR(200),
    created_at TIMESTAMP,
    last_modified TIMESTAMP
);

-- 2. Work table (SINGLE UNIFIED DEFINITION)
CREATE TABLE work (
    work_id VARCHAR(50) PRIMARY KEY,
    title VARCHAR(1000),
    first_publish_year INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 3. ISBN table
CREATE TABLE isbn (
    isbn_id BIGSERIAL PRIMARY KEY,
    edition_id VARCHAR(50) NOT NULL,
    isbn_value VARCHAR(13) NOT NULL,
    isbn_type VARCHAR(10),
    FOREIGN KEY (edition_id) REFERENCES edition(edition_id) ON DELETE CASCADE
);

-- 4. Publisher table
CREATE TABLE publisher (
    publisher_id SERIAL PRIMARY KEY,
    name VARCHAR(500) NOT NULL UNIQUE
);

-- 5. Edition-Publisher junction table
CREATE TABLE edition_publisher (
    edition_id VARCHAR(50) NOT NULL,
    publisher_id INTEGER NOT NULL,
    PRIMARY KEY (edition_id, publisher_id),
    FOREIGN KEY (edition_id) REFERENCES edition(edition_id) ON DELETE CASCADE,
    FOREIGN KEY (publisher_id) REFERENCES publisher(publisher_id) ON DELETE CASCADE
);

-- 6. Subject table
CREATE TABLE subject (
    subject_id SERIAL PRIMARY KEY,
    name VARCHAR(500) NOT NULL UNIQUE
);

-- 7. Edition-Subject junction table
CREATE TABLE edition_subject (
    edition_id VARCHAR(50) NOT NULL,
    subject_id INTEGER NOT NULL,
    PRIMARY KEY (edition_id, subject_id),
    FOREIGN KEY (edition_id) REFERENCES edition(edition_id) ON DELETE CASCADE,
    FOREIGN KEY (subject_id) REFERENCES subject(subject_id) ON DELETE CASCADE
);

-- 8. Language table
CREATE TABLE language (
    language_code VARCHAR(10) PRIMARY KEY,
    name VARCHAR(100)
);

-- 9. Edition-Language junction table
CREATE TABLE edition_language (
    edition_id VARCHAR(50) NOT NULL,
    language_code VARCHAR(10) NOT NULL,
    PRIMARY KEY (edition_id, language_code),
    FOREIGN KEY (edition_id) REFERENCES edition(edition_id) ON DELETE CASCADE,
    FOREIGN KEY (language_code) REFERENCES language(language_code) ON DELETE CASCADE
);

-- ============================================================
-- AUTHOR TABLES (NEW - FEATURE 4)
-- ============================================================

-- 10. Author table
CREATE TABLE author (
    author_id SERIAL PRIMARY KEY,
    author_key VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(500) NOT NULL,
    birth_date VARCHAR(50),
    death_date VARCHAR(50),
    bio TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 11. Work-Author junction table (many-to-many)
CREATE TABLE work_author (
    work_id VARCHAR(50) NOT NULL,
    author_id INTEGER NOT NULL,
    author_order INTEGER DEFAULT 1,
    PRIMARY KEY (work_id, author_id),
    FOREIGN KEY (work_id) REFERENCES work(work_id) ON DELETE CASCADE,
    FOREIGN KEY (author_id) REFERENCES author(author_id) ON DELETE CASCADE
);

-- ============================================================
-- COMMUNITY READING TABLES (NEW - FEATURE 5)
-- ============================================================

-- 12. Ratings table
CREATE TABLE rating (
    rating_id SERIAL PRIMARY KEY,
    work_id VARCHAR(50) NOT NULL,
    edition_id VARCHAR(50),
    rating DECIMAL(2,1) NOT NULL CHECK (rating >= 1 AND rating <= 5),
    rated_at DATE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (work_id) REFERENCES work(work_id) ON DELETE CASCADE,
    FOREIGN KEY (edition_id) REFERENCES edition(edition_id) ON DELETE SET NULL
);

-- 13. Reading log table
CREATE TABLE reading_log (
    log_id SERIAL PRIMARY KEY,
    work_id VARCHAR(50) NOT NULL,
    edition_id VARCHAR(50),
    shelf VARCHAR(30) NOT NULL,
    shelved_at DATE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (work_id) REFERENCES work(work_id) ON DELETE CASCADE,
    FOREIGN KEY (edition_id) REFERENCES edition(edition_id) ON DELETE SET NULL,
    CHECK (shelf IN ('Want to Read', 'Currently Reading', 'Already Read'))
);

-- ============================================================
-- SEED DATA
-- ============================================================

-- Insert common languages
INSERT INTO language (language_code, name) VALUES
('eng', 'English'),
('spa', 'Spanish'),
('fre', 'French'),
('ger', 'German'),
('ita', 'Italian'),
('por', 'Portuguese'),
('rus', 'Russian'),
('jpn', 'Japanese'),
('chi', 'Chinese'),
('ara', 'Arabic')
ON CONFLICT DO NOTHING;