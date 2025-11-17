#!/usr/bin/env python3
"""
Filter ratings and reading logs to only include works in our database
"""

import sys
import psycopg2

DB_CONFIG = {
    'dbname': 'openlibrary',
    'user': 'atharvanegi',
    'host': 'localhost'
}

def get_valid_work_ids():
    """Get all work_ids from database"""
    conn = psycopg2.connect(**DB_CONFIG)
    cursor = conn.cursor()
    
    cursor.execute("SELECT work_id FROM work")
    work_ids = set(row[0] for row in cursor.fetchall())
    
    cursor.close()
    conn.close()
    
    return work_ids

def filter_ratings(input_file, output_file, valid_works, limit=None):
    """Filter ratings file to only include valid work_ids"""
    print(f"🔍 Filtering ratings from {input_file}")
    print(f"   Valid works: {len(valid_works):,}")
    
    matched = 0
    skipped = 0
    
    with open(input_file, 'r', encoding='utf-8') as fin:
        with open(output_file, 'w', encoding='utf-8') as fout:
            for line_num, line in enumerate(fin, 1):
                if limit and matched >= limit:
                    break
                
                if line_num % 1000000 == 0:
                    print(f"   Processed {line_num:,} lines, matched {matched:,}, skipped {skipped:,}")
                
                parts = line.strip().split('\t')
                if len(parts) >= 4:
                    work_id = parts[0].strip()
                    if work_id in valid_works:
                        fout.write(line)
                        matched += 1
                    else:
                        skipped += 1
                else:
                    skipped += 1
    
    print(f"\n✅ Filtered ratings complete!")
    print(f"   Matched: {matched:,}")
    print(f"   Skipped: {skipped:,}")
    print(f"   Output: {output_file}")
    
    return matched

def filter_reading_logs(input_file, output_file, valid_works, limit=None):
    """Filter reading logs to only include valid work_ids"""
    print(f"\n🔍 Filtering reading logs from {input_file}")
    print(f"   Valid works: {len(valid_works):,}")
    
    matched = 0
    skipped = 0
    
    with open(input_file, 'r', encoding='utf-8') as fin:
        with open(output_file, 'w', encoding='utf-8') as fout:
            for line_num, line in enumerate(fin, 1):
                if limit and matched >= limit:
                    break
                
                if line_num % 1000000 == 0:
                    print(f"   Processed {line_num:,} lines, matched {matched:,}, skipped {skipped:,}")
                
                parts = line.strip().split('\t')
                if len(parts) >= 4:
                    work_id = parts[0].strip()
                    if work_id in valid_works:
                        fout.write(line)
                        matched += 1
                    else:
                        skipped += 1
                else:
                    skipped += 1
    
    print(f"\n✅ Filtered reading logs complete!")
    print(f"   Matched: {matched:,}")
    print(f"   Skipped: {skipped:,}")
    print(f"   Output: {output_file}")
    
    return matched

if __name__ == '__main__':
    if len(sys.argv) < 4:
        print("Usage: python3 filter_community_data.py <ratings_file> <readlog_file> <output_dir> [limit]")
        print("\nExample:")
        print("  python3 filter_community_data.py \\")
        print("    ../data/ol_dump_ratings.txt \\")
        print("    ../data/ol_dump_reading-log.txt \\")
        print("    ../data/filtered \\")
        print("    100000")
        sys.exit(1)
    
    ratings_file = sys.argv[1]
    readlog_file = sys.argv[2]
    output_dir = sys.argv[3]
    limit = int(sys.argv[4]) if len(sys.argv) > 4 else None
    
    import os
    os.makedirs(output_dir, exist_ok=True)
    
    print("="*70)
    print("🔧 FILTERING COMMUNITY DATA")
    print("="*70)
    
    # Get valid work IDs from database
    print("\n📊 Loading work IDs from database...")
    valid_works = get_valid_work_ids()
    print(f"   Found {len(valid_works):,} works in database")
    
    # Filter ratings
    ratings_output = os.path.join(output_dir, 'filtered_ratings.txt')
    matched_ratings = filter_ratings(ratings_file, ratings_output, valid_works, limit)
    
    # Filter reading logs
    readlog_output = os.path.join(output_dir, 'filtered_reading_logs.txt')
    matched_logs = filter_reading_logs(readlog_file, readlog_output, valid_works, limit)
    
    print("\n" + "="*70)
    print("🎉 FILTERING COMPLETE!")
    print("="*70)
    print(f"\n📁 Output files:")
    print(f"   Ratings:      {ratings_output} ({matched_ratings:,} records)")
    print(f"   Reading logs: {readlog_output} ({matched_logs:,} records)")
    print("\n✅ Now import these filtered files:")
    print(f"   python3 importer.py ratings {ratings_output}")
    print(f"   python3 importer.py readlogs {readlog_output}")