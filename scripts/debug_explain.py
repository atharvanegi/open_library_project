#!/usr/bin/env python3
import psycopg2
import psycopg2.extras

DB_CONFIG = {
    'dbname': 'openlibrary',
    'user': 'atharvanegi',
    'host': 'localhost'
}

conn = psycopg2.connect(**DB_CONFIG)
cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

# Test 1: Simple query
print("Test 1: Simple COUNT")
cursor.execute("SELECT COUNT(*) as count FROM edition")
print(cursor.fetchone())

# Test 2: EXPLAIN without JSON
print("\nTest 2: EXPLAIN (text format)")
cursor.execute("EXPLAIN SELECT * FROM edition LIMIT 1")
for row in cursor.fetchall():
    print(row)

# Test 3: EXPLAIN with JSON
print("\nTest 3: EXPLAIN with JSON format")
try:
    cursor.execute("EXPLAIN (ANALYZE, FORMAT JSON) SELECT * FROM edition LIMIT 1")
    result = cursor.fetchone()
    print(f"Result type: {type(result)}")
    print(f"Result: {result}")
    if result:
        print(f"First element type: {type(result[0])}")
        print(f"First element: {result[0]}")
except Exception as e:
    print(f"ERROR: {e}")

cursor.close()
conn.close()