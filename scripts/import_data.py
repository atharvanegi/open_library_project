#!/usr/bin/env python3
"""
Import orchestrator - Imports data in correct order
Run this script to import all your subset data
"""

import os
import sys
from importer import (
    import_works_file,
    import_authors_file,
    import_editions_file,
    import_ratings_file,
    import_reading_logs_file
)

# Data file paths - UPDATE THESE TO MATCH YOUR FILE LOCATIONS
DATA_DIR = "/Users/atharvanegi/Documents/fall2025/Database/openlibrary-project/data"  # Change this to your data directory

FILES = {
    'works': f'{DATA_DIR}/subset_works.txt',
    'authors': f'{DATA_DIR}/subset_authors.txt',
    'editions': f'{DATA_DIR}/subset_editions.txt',
    'ratings': f'{DATA_DIR}/ol_dump_ratings.txt',
    'readlogs': f'{DATA_DIR}/ol_dump_reading-log.txt'
}

# Limits for testing (set to None for full import)
LIMITS = {
    'works': 1000,      # Start with 1000 works
    'authors': 500,     # Start with 500 authors
    'editions': 10000,  # You mentioned you have 10K editions
    'ratings': 50000,   # 50K ratings for testing
    'readlogs': 50000   # 50K reading logs for testing
}

def check_file_exists(filepath):
    """Check if file exists"""
    if not os.path.exists(filepath):
        print(f"❌ File not found: {filepath}")
        return False
    print(f"✅ Found: {filepath}")
    return True

def import_all_data(test_mode=True):
    """
    Import all data in the correct order
    
    Order matters:
    1. Works (no dependencies)
    2. Authors (no dependencies)
    3. Editions (depends on works)
    4. Ratings (depends on works and editions)
    5. Reading logs (depends on works and editions)
    """
    
    print("="*70)
    print("🚀 OPEN LIBRARY DATA IMPORT")
    print("="*70)
    
    if test_mode:
        print("\n⚠️  TEST MODE - Using limits")
        print("   Set test_mode=False in script to import all data")
        limits = LIMITS
    else:
        print("\n🔥 FULL IMPORT MODE - No limits")
        limits = {k: None for k in LIMITS.keys()}
    
    print("\n📁 Checking files...")
    for name, filepath in FILES.items():
        if not check_file_exists(filepath):
            print(f"\n❌ Missing file: {filepath}")
            print("   Please update DATA_DIR in the script or add the file")
            return False
    
    print("\n" + "="*70)
    print("Starting import process...")
    print("="*70)
    
    results = {}
    
    # Step 1: Import Works
    print("\n\n📚 STEP 1: Importing Works")
    print("-"*70)
    try:
        results['works'] = import_works_file(FILES['works'], limits['works'])
    except Exception as e:
        print(f"❌ Error importing works: {e}")
        return False
    
    # Step 2: Import Authors
    print("\n\n👤 STEP 2: Importing Authors")
    print("-"*70)
    try:
        results['authors'] = import_authors_file(FILES['authors'], limits['authors'])
    except Exception as e:
        print(f"❌ Error importing authors: {e}")
        return False
    
    # Step 3: Import Editions
    print("\n\n📖 STEP 3: Importing Editions")
    print("-"*70)
    try:
        results['editions'] = import_editions_file(FILES['editions'], limits['editions'])
    except Exception as e:
        print(f"❌ Error importing editions: {e}")
        return False
    
    # Step 4: Import Ratings
    print("\n\n⭐ STEP 4: Importing Ratings")
    print("-"*70)
    try:
        results['ratings'] = import_ratings_file(FILES['ratings'], limits['ratings'])
    except Exception as e:
        print(f"❌ Error importing ratings: {e}")
        # Don't return False - ratings are optional
        results['ratings'] = 0
    
    # Step 5: Import Reading Logs
    print("\n\n📝 STEP 5: Importing Reading Logs")
    print("-"*70)
    try:
        results['readlogs'] = import_reading_logs_file(FILES['readlogs'], limits['readlogs'])
    except Exception as e:
        print(f"❌ Error importing reading logs: {e}")
        # Don't return False - reading logs are optional
        results['readlogs'] = 0
    
    # Final Summary
    print("\n\n" + "="*70)
    print("🎉 IMPORT COMPLETE!")
    print("="*70)
    print("\n📊 Summary:")
    print(f"   Works:        {results['works']:,}")
    print(f"   Authors:      {results['authors']:,}")
    print(f"   Editions:     {results['editions']:,}")
    print(f"   Ratings:      {results['ratings']:,}")
    print(f"   Reading Logs: {results['readlogs']:,}")
    print("\n" + "="*70)
    
    print("\n✅ Next steps:")
    print("   1. Run: psql openlibrary -f create_indexes.sql")
    print("   2. Start backend: python3 api.py")
    print("   3. Start frontend: cd frontend && npm start")
    
    return True

if __name__ == '__main__':
    # Check command line argument
    test_mode = True
    if len(sys.argv) > 1 and sys.argv[1].lower() == 'full':
        test_mode = False
    
    success = import_all_data(test_mode=test_mode)
    
    if success:
        sys.exit(0)
    else:
        sys.exit(1)