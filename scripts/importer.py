#!/usr/bin/env python3
"""
Complete importer for all Open Library data
Handles: works, authors, editions, ratings, reading logs
"""

import sys
import psycopg2
from psycopg2.extras import execute_batch
from parser import (
    parse_edition_line,
    parse_work_line,
    parse_author_line,
    parse_rating_line,
    parse_reading_log_line
)

# Database connection config
DB_CONFIG = {
    'dbname': 'openlibrary',
    'user': 'atharvanegi',  # Change this to your username
    'host': 'localhost'
}

def get_connection():
    """Create database connection"""
    return psycopg2.connect(**DB_CONFIG)

# Caches
publisher_cache = {}
subject_cache = {}
author_cache = {}
work_cache = set()

# ============================================================
# HELPER FUNCTIONS
# ============================================================

def get_or_create_publisher(cursor, name):
    """Get publisher_id or create new publisher"""
    if name in publisher_cache:
        return publisher_cache[name]
    
    cursor.execute("SELECT publisher_id FROM publisher WHERE name = %s", [name])
    result = cursor.fetchone()
    
    if result:
        publisher_cache[name] = result[0]
        return result[0]
    
    cursor.execute(
        "INSERT INTO publisher (name) VALUES (%s) ON CONFLICT (name) DO UPDATE SET name = EXCLUDED.name RETURNING publisher_id",
        [name]
    )
    publisher_id = cursor.fetchone()[0]
    publisher_cache[name] = publisher_id
    return publisher_id

def get_or_create_subject(cursor, name):
    """Get subject_id or create new subject"""
    if name in subject_cache:
        return subject_cache[name]
    
    cursor.execute("SELECT subject_id FROM subject WHERE name = %s", [name])
    result = cursor.fetchone()
    
    if result:
        subject_cache[name] = result[0]
        return result[0]
    
    cursor.execute(
        "INSERT INTO subject (name) VALUES (%s) ON CONFLICT (name) DO UPDATE SET name = EXCLUDED.name RETURNING subject_id",
        [name]
    )
    subject_id = cursor.fetchone()[0]
    subject_cache[name] = subject_id
    return subject_id

# ============================================================
# WORK IMPORTER
# ============================================================

def import_work(cursor, work_data):
    """Import a single work"""
    try:
        cursor.execute("""
            INSERT INTO work (work_id, title, first_publish_year)
            VALUES (%s, %s, %s)
            ON CONFLICT (work_id) DO UPDATE 
            SET title = EXCLUDED.title,
                first_publish_year = EXCLUDED.first_publish_year
        """, [
            work_data['work_id'],
            work_data['title'],
             work_data['first_publish_year']
        ])
        
        work_cache.add(work_data['work_id'])
        return True
        
    except Exception as e:
        print(f"  ❌ Error importing work {work_data['work_id']}: {e}")
        return False

def import_works_file(filename, limit=None):
    """Import works from dump file"""
    conn = get_connection()
    cursor = conn.cursor()
    
    successful = 0
    failed = 0
    skipped = 0
    batch_size = 1000
    
    print(f"🚀 Importing works from {filename}")
    if limit:
        print(f"   Limiting to {limit} records")
    print()
    
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            for i, line in enumerate(f):
                if limit and successful >= limit:
                    break
                
                work_data = parse_work_line(line)
                
                if not work_data:
                    skipped += 1
                    continue
                
                if import_work(cursor, work_data):
                    successful += 1
                else:
                    failed += 1
                
                if (successful + failed) % batch_size == 0:
                    conn.commit()
                    print(f"✅ Processed {successful + failed:,} | Success: {successful:,} | Failed: {failed:,} | Skipped: {skipped:,}")
        
        conn.commit()
        
        print("\n" + "="*60)
        print("🎉 Works import complete!")
        print(f"   ✅ Successful: {successful:,}")
        print(f"   ❌ Failed: {failed:,}")
        print(f"   ⏭️  Skipped: {skipped:,}")
        print("="*60)
        
    finally:
        cursor.close()
        conn.close()
    
    return successful

# ============================================================
# AUTHOR IMPORTER
# ============================================================

def import_author(cursor, author_data):
    """Import a single author"""
    try:
        cursor.execute("""
            INSERT INTO author (author_key, name, birth_date, death_date, bio)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (author_key) DO UPDATE 
            SET name = EXCLUDED.name,
                birth_date = EXCLUDED.birth_date,
                death_date = EXCLUDED.death_date,
                bio = EXCLUDED.bio
            RETURNING author_id
        """, [
            author_data['author_key'],
            author_data['name'],
            author_data['birth_date'],
            author_data['death_date'],
            author_data['bio']
        ])
        
        author_id = cursor.fetchone()[0]
        author_cache[author_data['author_key']] = author_id
        return True
        
    except Exception as e:
        print(f"  ❌ Error importing author {author_data['author_key']}: {e}")
        return False

def import_authors_file(filename, limit=None):
    """Import authors from dump file"""
    conn = get_connection()
    cursor = conn.cursor()
    
    successful = 0
    failed = 0
    skipped = 0
    batch_size = 1000
    
    print(f"🚀 Importing authors from {filename}")
    if limit:
        print(f"   Limiting to {limit} records")
    print()
    
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            for i, line in enumerate(f):
                if limit and successful >= limit:
                    break
                
                author_data = parse_author_line(line)
                
                if not author_data:
                    skipped += 1
                    continue
                
                if import_author(cursor, author_data):
                    successful += 1
                else:
                    failed += 1
                
                if (successful + failed) % batch_size == 0:
                    conn.commit()
                    print(f"✅ Processed {successful + failed:,} | Success: {successful:,} | Failed: {failed:,} | Skipped: {skipped:,}")
        
        conn.commit()
        
        print("\n" + "="*60)
        print("🎉 Authors import complete!")
        print(f"   ✅ Successful: {successful:,}")
        print(f"   ❌ Failed: {failed:,}")
        print(f"   ⏭️  Skipped: {skipped:,}")
        print("="*60)
        
    finally:
        cursor.close()
        conn.close()
    
    return successful

# ============================================================
# EDITION IMPORTER
# ============================================================

def import_edition(cursor, edition_data):
    """Import single edition and all related data"""
    try:
        # 1. Insert edition
        cursor.execute("""
            INSERT INTO edition (
                edition_id, work_id, title, subtitle,
                publish_date, publish_year, publish_country,
                number_of_pages, physical_format, edition_name,
                created_at, last_modified
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (edition_id) DO NOTHING
        """, [
            edition_data['edition_id'],
            edition_data['work_id'],
            edition_data['title'],
            edition_data['subtitle'],
            edition_data['publish_date'],
            edition_data['publish_year'],
            edition_data['publish_country'],
            edition_data['number_of_pages'],
            edition_data['physical_format'],
            edition_data['edition_name'],
            edition_data['created_at'],
            edition_data['last_modified']
        ])
        
        edition_id = edition_data['edition_id']
        
        # 2. Insert ISBNs
        for isbn in edition_data['isbn_13']:
            if isbn and len(isbn) <= 13:
                try:
                    cursor.execute("""
                        INSERT INTO isbn (edition_id, isbn_value, isbn_type)
                        VALUES (%s, %s, '13')
                        ON CONFLICT DO NOTHING
                    """, [edition_id, isbn])
                except:
                    pass
        
        for isbn in edition_data['isbn_10']:
            if isbn and len(isbn) <= 13:
                try:
                    cursor.execute("""
                        INSERT INTO isbn (edition_id, isbn_value, isbn_type)
                        VALUES (%s, %s, '10')
                        ON CONFLICT DO NOTHING
                    """, [edition_id, isbn])
                except:
                    pass
        
        # 3. Insert publishers
        for pub_name in edition_data['publishers'][:5]:
            if pub_name and len(pub_name.strip()) > 0:
                pub_id = get_or_create_publisher(cursor, pub_name.strip())
                cursor.execute("""
                    INSERT INTO edition_publisher (edition_id, publisher_id)
                    VALUES (%s, %s)
                    ON CONFLICT DO NOTHING
                """, [edition_id, pub_id])
        
        # 4. Insert subjects
        for subj_name in edition_data['subjects'][:10]:
            if subj_name and len(subj_name.strip()) > 0:
                subj_id = get_or_create_subject(cursor, subj_name.strip())
                cursor.execute("""
                    INSERT INTO edition_subject (edition_id, subject_id)
                    VALUES (%s, %s)
                    ON CONFLICT DO NOTHING
                """, [edition_id, subj_id])
        
        # 5. Insert languages
        for lang_code in edition_data['languages']:
            if lang_code:
                cursor.execute("""
                    INSERT INTO language (language_code)
                    VALUES (%s)
                    ON CONFLICT DO NOTHING
                """, [lang_code])
                
                cursor.execute("""
                    INSERT INTO edition_language (edition_id, language_code)
                    VALUES (%s, %s)
                    ON CONFLICT DO NOTHING
                """, [edition_id, lang_code])
        
        return True
        
    except Exception as e:
        print(f"  ❌ Error importing {edition_data['edition_id']}: {e}")
        return False

def import_editions_file(filename, limit=None):
    """Import editions from dump file"""
    conn = get_connection()
    cursor = conn.cursor()
    
    successful = 0
    failed = 0
    skipped = 0
    batch_size = 100
    
    print(f"🚀 Importing editions from {filename}")
    if limit:
        print(f"   Limiting to {limit} records")
    print()
    
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            for i, line in enumerate(f):
                if limit and successful >= limit:
                    break
                
                edition_data = parse_edition_line(line)
                
                if not edition_data:
                    skipped += 1
                    continue
                
                if import_edition(cursor, edition_data):
                    successful += 1
                else:
                    failed += 1
                
                if (successful + failed) % batch_size == 0:
                    conn.commit()
                    print(f"✅ Processed {successful + failed:,} | Success: {successful:,} | Failed: {failed:,} | Skipped: {skipped:,}")
        
        conn.commit()
        
        print("\n" + "="*60)
        print("🎉 Editions import complete!")
        print(f"   ✅ Successful: {successful:,}")
        print(f"   ❌ Failed: {failed:,}")
        print(f"   ⏭️  Skipped: {skipped:,}")
        print("="*60)
        
    finally:
        cursor.close()
        conn.close()
    
    return successful

# ============================================================
# RATINGS IMPORTER
# ============================================================

def import_ratings_file(filename, limit=None):
    """Import ratings from dump file"""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Get valid edition IDs to avoid foreign key errors
    print("📊 Loading valid edition IDs from database...")
    cursor.execute("SELECT edition_id FROM edition")
    valid_editions = set(row[0] for row in cursor.fetchall())
    print(f"   Found {len(valid_editions):,} valid editions")
    
    successful = 0
    failed = 0
    skipped = 0
    batch_size = 10000
    batch = []
    
    print(f"\n🚀 Importing ratings from {filename}")
    if limit:
        print(f"   Limiting to {limit} records")
    print()
    
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            for i, line in enumerate(f):
                if limit and successful >= limit:
                    break
                
                rating_data = parse_rating_line(line)
                
                if not rating_data:
                    skipped += 1
                    continue
                
                # Set edition_id to NULL if it doesn't exist in our database
                edition_id = rating_data['edition_id']
                if edition_id and edition_id not in valid_editions:
                    edition_id = None
                
                batch.append((
                    rating_data['work_id'],
                    edition_id,
                    rating_data['rating'],
                    rating_data['rated_at']
                ))
                
                if len(batch) >= batch_size:
                    try:
                        execute_batch(cursor, """
                            INSERT INTO rating (work_id, edition_id, rating, rated_at)
                            VALUES (%s, %s, %s, %s)
                            ON CONFLICT DO NOTHING
                        """, batch)
                        conn.commit()
                        successful += len(batch)
                        print(f"✅ Imported {successful:,} ratings | Skipped: {skipped:,}")
                        batch = []
                    except Exception as e:
                        print(f"❌ Batch error: {e}")
                        failed += len(batch)
                        batch = []
        
        # Import remaining
        if batch:
            try:
                execute_batch(cursor, """
                    INSERT INTO rating (work_id, edition_id, rating, rated_at)
                    VALUES (%s, %s, %s, %s)
                    ON CONFLICT DO NOTHING
                """, batch)
                conn.commit()
                successful += len(batch)
            except Exception as e:
                print(f"❌ Final batch error: {e}")
                failed += len(batch)
        
        print("\n" + "="*60)
        print("🎉 Ratings import complete!")
        print(f"   ✅ Successful: {successful:,}")
        print(f"   ❌ Failed: {failed:,}")
        print(f"   ⏭️  Skipped: {skipped:,}")
        print("="*60)
        
    finally:
        cursor.close()
        conn.close()
    
    return successful

# ============================================================
# READING LOG IMPORTER
# ============================================================

def import_reading_logs_file(filename, limit=None):
    """Import reading logs from dump file"""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Get valid edition IDs to avoid foreign key errors
    print("📊 Loading valid edition IDs from database...")
    cursor.execute("SELECT edition_id FROM edition")
    valid_editions = set(row[0] for row in cursor.fetchall())
    print(f"   Found {len(valid_editions):,} valid editions")
    
    successful = 0
    failed = 0
    skipped = 0
    batch_size = 10000
    batch = []
    
    print(f"\n🚀 Importing reading logs from {filename}")
    if limit:
        print(f"   Limiting to {limit} records")
    print()
    
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            for i, line in enumerate(f):
                if limit and successful >= limit:
                    break
                
                log_data = parse_reading_log_line(line)
                
                if not log_data:
                    skipped += 1
                    continue
                
                # Set edition_id to NULL if it doesn't exist in our database
                edition_id = log_data['edition_id']
                if edition_id and edition_id not in valid_editions:
                    edition_id = None
                
                batch.append((
                    log_data['work_id'],
                    edition_id,
                    log_data['shelf'],
                    log_data['shelved_at']
                ))
                
                if len(batch) >= batch_size:
                    try:
                        execute_batch(cursor, """
                            INSERT INTO reading_log (work_id, edition_id, shelf, shelved_at)
                            VALUES (%s, %s, %s, %s)
                            ON CONFLICT DO NOTHING
                        """, batch)
                        conn.commit()
                        successful += len(batch)
                        print(f"✅ Imported {successful:,} logs | Skipped: {skipped:,}")
                        batch = []
                    except Exception as e:
                        print(f"❌ Batch error: {e}")
                        failed += len(batch)
                        batch = []
        
        # Import remaining
        if batch:
            try:
                execute_batch(cursor, """
                    INSERT INTO reading_log (work_id, edition_id, shelf, shelved_at)
                    VALUES (%s, %s, %s, %s)
                    ON CONFLICT DO NOTHING
                """, batch)
                conn.commit()
                successful += len(batch)
            except Exception as e:
                print(f"❌ Final batch error: {e}")
                failed += len(batch)
        
        print("\n" + "="*60)
        print("🎉 Reading logs import complete!")
        print(f"   ✅ Successful: {successful:,}")
        print(f"   ❌ Failed: {failed:,}")
        print(f"   ⏭️  Skipped: {skipped:,}")
        print("="*60)
        
    finally:
        cursor.close()
        conn.close()
    
    return successful

# ============================================================
# LINK WORKS AND AUTHORS
# ============================================================

def link_works_authors():
    """Create work_author relationships after both works and authors are imported"""
    print("\n🔗 Linking works and authors...")
    
    conn = get_connection()
    cursor = conn.cursor()
    
    # This would need to re-parse works to get author relationships
    # For now, we'll skip this and do it during work import
    
    cursor.close()
    conn.close()

# ============================================================
# MAIN
# ============================================================

if __name__ == '__main__':
    if len(sys.argv) < 3:
        print("Usage: python3 importer_complete.py <type> <file_path> [limit]")
        print("\nTypes:")
        print("  works      - Import works")
        print("  authors    - Import authors")
        print("  editions   - Import editions")
        print("  ratings    - Import ratings")
        print("  readlogs   - Import reading logs")
        print("\nExample:")
        print("  python3 importer_complete.py editions data/subset_editions.txt 1000")
        sys.exit(1)
    
    data_type = sys.argv[1].lower()
    file_path = sys.argv[2]
    limit = int(sys.argv[3]) if len(sys.argv) > 3 else None
    
    if data_type == 'works':
        import_works_file(file_path, limit)
    elif data_type == 'authors':
        import_authors_file(file_path, limit)
    elif data_type == 'editions':
        import_editions_file(file_path, limit)
    elif data_type == 'ratings':
        import_ratings_file(file_path, limit)
    elif data_type == 'readlogs':
        import_reading_logs_file(file_path, limit)
    else:
        print(f"❌ Unknown type: {data_type}")
        print("Valid types: works, authors, editions, ratings, readlogs")
        sys.exit(1)