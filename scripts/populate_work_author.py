#!/usr/bin/env python3
import json
import psycopg2
from psycopg2.extras import execute_batch

def get_connection():
    return psycopg2.connect(
        dbname='openlibrary',
        user='atharvanegi',
        host='localhost'
    )

author_cache = {}
work_cache = set()
new_authors_created = 0
new_works_created = 0

def ensure_work_exists(cur, conn, work_id, title=None):
    global new_works_created
    
    if work_id in work_cache:
        return True
    
    # Check if exists
    cur.execute("SELECT 1 FROM work WHERE work_id = %s", [work_id])
    if cur.fetchone():
        work_cache.add(work_id)
        return True
    
    # Create work
    try:
        cur.execute("""
            INSERT INTO work (work_id, title)
            VALUES (%s, %s)
            ON CONFLICT (work_id) DO NOTHING
        """, [work_id, title or f"Work {work_id}"])
        conn.commit()
        work_cache.add(work_id)
        new_works_created += 1
        return True
    except:
        conn.rollback()
        return False

def get_or_create_author(cur, conn, author_key):
    global new_authors_created
    
    if author_key in author_cache:
        return author_cache[author_key]
    
    # Try to find existing
    cur.execute("SELECT author_id FROM author WHERE author_key = %s", [author_key])
    result = cur.fetchone()
    
    if result:
        author_cache[author_key] = result[0]
        return result[0]
    
    # Create new author
    author_name = f"Author {author_key.split('/')[-1]}"
    
    try:
        cur.execute("""
            INSERT INTO author (author_key, name)
            VALUES (%s, %s)
            RETURNING author_id
        """, [author_key, author_name])
        conn.commit()
        
        author_id = cur.fetchone()[0]
        author_cache[author_key] = author_id
        new_authors_created += 1
        return author_id
        
    except:
        conn.rollback()
        cur.execute("SELECT author_id FROM author WHERE author_key = %s", [author_key])
        result = cur.fetchone()
        if result:
            author_cache[author_key] = result[0]
            return result[0]
        return None

def populate_work_author(works_file):
    conn = get_connection()
    cur = conn.cursor()
    
    print(f"📚 Processing {works_file}...\n")
    
    batch = []
    total_imported = 0
    line_num = 0
    
    with open(works_file, 'r', encoding='utf-8') as f:
        for line in f:
            line_num += 1
            
            if line_num % 50000 == 0:
                print(f"  Line {line_num:,} | Links: {total_imported:,} | Batch: {len(batch)} | Works: {new_works_created:,} | Authors: {new_authors_created:,}")
            
            try:
                parts = line.strip().split('\t')
                if len(parts) < 5 or parts[0] != '/type/work':
                    continue
                
                data = json.loads(parts[4])
                work_id = parts[1]
                work_title = data.get('title', None)
                
                if 'authors' not in data:
                    continue
                
                # Ensure work exists FIRST
                if not ensure_work_exists(cur, conn, work_id, work_title):
                    continue
                
                for idx, author_entry in enumerate(data['authors']):
                    try:
                        if isinstance(author_entry, dict) and 'author' in author_entry:
                            author_ref = author_entry['author']
                            
                            if isinstance(author_ref, dict) and 'key' in author_ref:
                                author_key = author_ref['key']
                            elif isinstance(author_ref, str):
                                author_key = author_ref
                            else:
                                continue
                            
                            author_id = get_or_create_author(cur, conn, author_key)
                            
                            if author_id:
                                batch.append((work_id, author_id, idx + 1))
                                
                    except:
                        continue
                
                # Commit batch every 100 links OR every 10K lines
                if len(batch) >= 100 or (line_num % 10000 == 0 and batch):
                    try:
                        execute_batch(cur, """
                            INSERT INTO work_author (work_id, author_id, author_order)
                            VALUES (%s, %s, %s)
                            ON CONFLICT (work_id, author_id) DO NOTHING
                        """, batch)
                        conn.commit()
                        total_imported += len(batch)
                        batch = []
                    except Exception as e:
                        print(f"\nError inserting batch: {e}")
                        conn.rollback()
                        batch = []
                    
            except:
                continue
    
    # Insert remaining
    if batch:
        try:
            execute_batch(cur, """
                INSERT INTO work_author (work_id, author_id, author_order)
                VALUES (%s, %s, %s)
                ON CONFLICT (work_id, author_id) DO NOTHING
            """, batch)
            conn.commit()
            total_imported += len(batch)
        except Exception as e:
            print(f"\nError inserting final batch: {e}")
    
    cur.close()
    conn.close()
    
    print(f"\n{'='*60}")
    print(f"✅ Complete!")
    print(f"   Links imported: {total_imported:,}")
    print(f"   Works created: {new_works_created:,}")
    print(f"   Authors created: {new_authors_created:,}")
    print(f"{'='*60}")

if __name__ == '__main__':
    populate_work_author('/Users/atharvanegi/Downloads/ol_dump_works_2025-09-30.txt')