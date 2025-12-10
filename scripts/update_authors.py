#!/usr/bin/env python3
"""
Update placeholder authors with real data from authors dump
"""

import json
import psycopg2
from psycopg2.extras import execute_batch
import sys

def get_connection():
    return psycopg2.connect(
        dbname='openlibrary',
        user='atharvanegi',
        host='localhost'
    )

def update_authors(authors_file):
    """Update authors with real data"""
    
    conn = get_connection()
    cur = conn.cursor()
    
    print(f"📚 Processing {authors_file}...\n")
    
    batch = []
    updated = 0
    not_found = 0
    line_num = 0
    
    with open(authors_file, 'r', encoding='utf-8') as f:
        for line in f:
            line_num += 1
            
            if line_num % 100000 == 0:
                print(f"  Line {line_num:,} | Updated {updated:,} | Not found: {not_found:,}")
            
            try:
                parts = line.strip().split('\t')
                if len(parts) < 5 or parts[0] != '/type/author':
                    continue
                
                data = json.loads(parts[4])
                author_key = parts[1]
                
                # Extract author data
                name = data.get('name', data.get('personal_name', None))
                if not name:
                    continue
                
                birth_date = data.get('birth_date')
                death_date = data.get('death_date')
                bio = data.get('bio')
                if isinstance(bio, dict):
                    bio = bio.get('value')
                
                batch.append((
                    name,
                    birth_date,
                    death_date,
                    bio,
                    author_key
                ))
                
                # Update in batches
                if len(batch) >= 1000:
                    execute_batch(cur, """
                        UPDATE author 
                        SET name = %s,
                            birth_date = %s,
                            death_date = %s,
                            bio = %s
                        WHERE author_key = %s
                    """, batch)
                    conn.commit()
                    updated += len(batch)
                    batch = []
                    
            except Exception as e:
                continue
    
    # Update remaining
    if batch:
        execute_batch(cur, """
            UPDATE author 
            SET name = %s,
                birth_date = %s,
                death_date = %s,
                bio = %s
            WHERE author_key = %s
        """, batch)
        conn.commit()
        updated += len(batch)
    
    cur.close()
    conn.close()
    
    print(f"\n{'='*60}")
    print(f"✅ Complete!")
    print(f"   Authors updated: {updated:,}")
    print(f"   Lines processed: {line_num:,}")
    print(f"{'='*60}")

if __name__ == '__main__':
    # Check if full dump exists
    import os
    
    possible_paths = [
        '/Users/atharvanegi/Downloads/ol_dump_authors_latest.txt',
        '/Users/atharvanegi/Downloads/ol_dump_authors_2025-09-30.txt',
        '/Users/atharvanegi/Documents/fall2025/Database/openlibrary-project/data/ol_dump_authors_latest.txt'
    ]
    
    authors_file = None
    for path in possible_paths:
        if os.path.exists(path):
            authors_file = path
            break
    
    if not authors_file:
        print("❌ Authors dump file not found!")
        print("Please download from: https://openlibrary.org/developers/dumps")
        print("Or provide path: python3 update_authors.py <path_to_authors_dump>")
        sys.exit(1)
    
    if len(sys.argv) > 1:
        authors_file = sys.argv[1]
    
    print(f"🚀 Updating authors from: {authors_file}\n")
    update_authors(authors_file)