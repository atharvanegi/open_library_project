#!/usr/bin/env python3
"""
Link works to authors by re-parsing works dump
This should be run AFTER both works and authors are imported
"""

import sys
import psycopg2
from parser import parse_work_line

DB_CONFIG = {
    'dbname': 'openlibrary',
    'user': 'atharvanegi',  # Change this
    'host': 'localhost'
}

def get_connection():
    return psycopg2.connect(**DB_CONFIG)

def get_author_id(cursor, author_key):
    """Get author_id from author_key"""
    cursor.execute("SELECT author_id FROM author WHERE author_key = %s", [author_key])
    result = cursor.fetchone()
    return result[0] if result else None

def link_work_authors(works_file, limit=None):
    """
    Re-parse works file and create work_author relationships
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    successful = 0
    failed = 0
    skipped = 0
    batch_size = 1000
    
    print(f"🔗 Linking works to authors from {works_file}")
    if limit:
        print(f"   Limiting to {limit} works")
    print()
    
    try:
        with open(works_file, 'r', encoding='utf-8') as f:
            for i, line in enumerate(f):
                if limit and successful >= limit:
                    break
                
                work_data = parse_work_line(line)
                
                if not work_data or not work_data['author_keys']:
                    skipped += 1
                    continue
                
                work_id = work_data['work_id']
                
                # Check if work exists
                cursor.execute("SELECT 1 FROM work WHERE work_id = %s", [work_id])
                if not cursor.fetchone():
                    skipped += 1
                    continue
                
                # Link each author
                author_order = 1
                for author_key in work_data['author_keys'][:10]:  # Limit to 10 authors per work
                    author_id = get_author_id(cursor, author_key)
                    
                    if author_id:
                        try:
                            cursor.execute("""
                                INSERT INTO work_author (work_id, author_id, author_order)
                                VALUES (%s, %s, %s)
                                ON CONFLICT DO NOTHING
                            """, [work_id, author_id, author_order])
                            author_order += 1
                        except Exception as e:
                            pass
                
                successful += 1
                
                if successful % batch_size == 0:
                    conn.commit()
                    print(f"✅ Processed {successful:,} works | Skipped: {skipped:,}")
        
        conn.commit()
        
        print("\n" + "="*60)
        print("🎉 Work-Author linking complete!")
        print(f"   ✅ Works linked: {successful:,}")
        print(f"   ⏭️  Skipped: {skipped:,}")
        
        # Show statistics
        cursor.execute("""
            SELECT 
                COUNT(DISTINCT work_id) as works_with_authors,
                COUNT(*) as total_relationships,
                ROUND(AVG(author_count), 2) as avg_authors_per_work
            FROM (
                SELECT work_id, COUNT(*) as author_count
                FROM work_author
                GROUP BY work_id
            ) subq
        """)
        stats = cursor.fetchone()
        
        if stats:
            print(f"\n📊 Statistics:")
            print(f"   Works with authors: {stats[0]:,}")
            print(f"   Total relationships: {stats[1]:,}")
            print(f"   Avg authors/work: {stats[2]}")
        
        print("="*60)
        
    finally:
        cursor.close()
        conn.close()
    
    return successful

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python3 link_work_authors.py <works_file> [limit]")
        print("Example: python3 link_work_authors.py data/subset_works.txt 1000")
        sys.exit(1)
    
    works_file = sys.argv[1]
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else None
    
    link_work_authors(works_file, limit)