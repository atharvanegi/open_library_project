#!/usr/bin/env python3
"""
Performance Testing Script
Tests all queries with EXPLAIN ANALYZE and documents performance
"""

import psycopg2
import psycopg2.extras
import json
from datetime import datetime

DB_CONFIG = {
    'dbname': 'openlibrary',
    'user': 'atharvanegi',
    'host': 'localhost'
}

def get_connection():
    return psycopg2.connect(**DB_CONFIG)

def test_query(cursor, name, query, params=None):
    """Run EXPLAIN ANALYZE on a query and return results"""
    explain_query = f"EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) {query}"
    
    try:
        cursor.execute(explain_query, params)
        result = cursor.fetchone()
        
        if not result:
            return {
                'name': name,
                'status': 'FAIL',
                'error': 'No EXPLAIN result returned'
            }
        
        # With RealDictCursor, result is RealDictRow with 'QUERY PLAN' key
        query_plan = result.get('QUERY PLAN') or result.get('query plan')
        
        if not query_plan:
            return {
                'name': name,
                'status': 'FAIL',
                'error': 'No QUERY PLAN in result'
            }
        
        # query_plan is already a list of dicts
        plan = query_plan[0]
        
        execution_time = plan.get('Execution Time', 0)
        planning_time = plan.get('Planning Time', 0)
        total_time = execution_time + planning_time
        
        print(f"\n{'='*60}")
        print(f"Query: {name}")
        print(f"{'='*60}")
        print(f"Planning Time: {planning_time:.2f} ms")
        print(f"Execution Time: {execution_time:.2f} ms")
        print(f"Total Time: {total_time:.2f} ms")
        
        return {
            'name': name,
            'planning_time_ms': round(planning_time, 2),
            'execution_time_ms': round(execution_time, 2),
            'total_time_ms': round(total_time, 2),
            'status': 'PASS' if total_time < 200 else 'SLOW'
        }
    except Exception as e:
        import traceback
        print(f"\nERROR in {name}: {str(e)}")
        traceback.print_exc()
        return {
            'name': name,
            'status': 'FAIL',
            'error': str(e)
        }

def main():
    try:
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    except Exception as e:
        print(f"Failed to connect to database: {e}")
        return
    
    results = []
    
    print("\n" + "="*60)
    print("OPEN LIBRARY DATABASE PERFORMANCE TESTS")
    print("="*60)
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Feature 1: Multi-Criteria Search
    results.append(test_query(
        cursor,
        "F1: Search by Title",
        """
        SELECT e.edition_id, e.title, e.publish_year, e.physical_format
        FROM edition e
        WHERE e.title ILIKE %s
        LIMIT 20
        """,
        ['%database%']
    ))
    
    results.append(test_query(
        cursor,
        "F1: Search with Multiple Filters",
        """
        SELECT e.edition_id, e.title, e.publish_year,
               array_agg(DISTINCT p.name) as publishers
        FROM edition e
        LEFT JOIN edition_publisher ep ON e.edition_id = ep.edition_id
        LEFT JOIN publisher p ON ep.publisher_id = p.publisher_id
        WHERE e.title ILIKE %s
          AND e.publish_year BETWEEN %s AND %s
        GROUP BY e.edition_id
        LIMIT 20
        """,
        ['%computer%', 1990, 2020]
    ))
    
    # Feature 2: ISBN Lookup
    results.append(test_query(
        cursor,
        "F2: ISBN Lookup",
        """
        SELECT e.edition_id, e.work_id, e.title
        FROM isbn i
        JOIN edition e ON i.edition_id = e.edition_id
        WHERE i.isbn_value = %s
        LIMIT 1
        """,
        ['9780110330488']
    ))
    
    results.append(test_query(
        cursor,
        "F2: Edition Comparison by Work",
        """
        SELECT e.edition_id, e.title, e.publish_year,
               array_agg(DISTINCT p.name) as publishers
        FROM edition e
        LEFT JOIN edition_publisher ep ON e.edition_id = ep.edition_id
        LEFT JOIN publisher p ON ep.publisher_id = p.publisher_id
        WHERE e.work_id = %s
        GROUP BY e.edition_id
        ORDER BY e.publish_year DESC NULLS LAST
        """,
        ['/works/OL262758W']
    ))
    
    # Feature 3: Analytics
    results.append(test_query(
        cursor,
        "F3: Publications by Decade",
        """
        SELECT FLOOR(publish_year / 10) * 10 as decade, COUNT(*) as count
        FROM edition
        WHERE publish_year >= 1900
        GROUP BY decade
        ORDER BY decade
        """
    ))
    
    results.append(test_query(
        cursor,
        "F3: Publisher Analytics",
        """
        SELECT p.name as publisher,
               COUNT(DISTINCT ep.edition_id) as total_editions,
               COUNT(DISTINCT e.work_id) as unique_works,
               ROUND(AVG(e.number_of_pages), 0) as avg_pages
        FROM publisher p
        JOIN edition_publisher ep ON p.publisher_id = ep.publisher_id
        JOIN edition e ON ep.edition_id = e.edition_id
        WHERE e.publish_year IS NOT NULL
        GROUP BY p.publisher_id, p.name
        HAVING COUNT(DISTINCT ep.edition_id) >= 10
        ORDER BY total_editions DESC
        LIMIT 30
        """
    ))
    
    results.append(test_query(
        cursor,
        "F3: Publisher-Subject Correlation",
        """
        SELECT p.name as publisher, s.name as subject, COUNT(*) as books
        FROM edition e
        JOIN edition_publisher ep ON e.edition_id = ep.edition_id
        JOIN publisher p ON ep.publisher_id = p.publisher_id
        JOIN edition_subject es ON e.edition_id = es.edition_id
        JOIN subject s ON es.subject_id = s.subject_id
        GROUP BY p.name, s.name
        HAVING COUNT(*) >= 10
        ORDER BY books DESC
        LIMIT 10
        """
    ))
    
    # Feature 4: Author Intelligence
    results.append(test_query(
        cursor,
        "F4: Author Search",
        """
        SELECT a.author_id, a.name,
               COUNT(DISTINCT wa.work_id) as work_count
        FROM author a
        LEFT JOIN work_author wa ON a.author_id = wa.author_id
        WHERE a.name ILIKE %s
        GROUP BY a.author_id, a.name
        LIMIT 20
        """,
        ['%king%']
    ))
    
    results.append(test_query(
        cursor,
        "F4: Prolific Authors",
        """
        SELECT a.author_id, a.name,
               COUNT(DISTINCT wa.work_id) as work_count
        FROM author a
        JOIN work_author wa ON a.author_id = wa.author_id
        GROUP BY a.author_id, a.name
        HAVING COUNT(DISTINCT wa.work_id) >= 1
        ORDER BY work_count DESC
        LIMIT 50
        """
    ))
    
    results.append(test_query(
        cursor,
        "F4: Collaborative Works",
        """
        SELECT w.title, COUNT(DISTINCT wa.author_id) as author_count
        FROM work w
        JOIN work_author wa ON w.work_id = wa.work_id
        GROUP BY w.work_id, w.title
        HAVING COUNT(DISTINCT wa.author_id) > 1
        ORDER BY author_count DESC
        LIMIT 50
        """
    ))
    
    # Feature 5: Community Trends
    results.append(test_query(
        cursor,
        "F5: Trending Books",
        """
        SELECT rl.work_id, COUNT(*) as add_count,
               AVG(r.rating) as avg_rating
        FROM reading_log rl
        LEFT JOIN rating r ON rl.work_id = r.work_id
        WHERE rl.shelf = %s
          AND rl.shelved_at >= CURRENT_DATE - INTERVAL '365 days'
        GROUP BY rl.work_id
        HAVING COUNT(*) >= 5
        ORDER BY add_count DESC
        LIMIT 20
        """,
        ['Want to Read']
    ))
    
    results.append(test_query(
        cursor,
        "F5: Underrated Gems",
        """
        SELECT w.work_id,
               ROUND(AVG(r.rating), 2) as avg_rating,
               COUNT(DISTINCT r.rating_id) as rating_count,
               COUNT(DISTINCT rl.log_id) FILTER (WHERE rl.shelf = 'Already Read') as read_count
        FROM work w
        LEFT JOIN rating r ON w.work_id = r.work_id
        LEFT JOIN reading_log rl ON w.work_id = rl.work_id
        GROUP BY w.work_id
        HAVING AVG(r.rating) >= 4.0
          AND COUNT(DISTINCT r.rating_id) BETWEEN 10 AND 100
          AND COUNT(DISTINCT rl.log_id) FILTER (WHERE rl.shelf = 'Already Read') < 50
        ORDER BY avg_rating DESC, rating_count ASC
        LIMIT 20
        """
    ))
    
    # Index usage check
    print("\n" + "="*60)
    print("INDEX USAGE STATISTICS")
    print("="*60)
    
    try:
        cursor.execute("""
            SELECT 
                schemaname,
                relname as tablename,
                indexrelname as indexname,
                idx_scan as scans,
                idx_tup_read as tuples_read,
                idx_tup_fetch as tuples_fetched
            FROM pg_stat_user_indexes
            WHERE schemaname = 'public'
            ORDER BY idx_scan DESC
        """)
        
        index_stats = cursor.fetchall()
        
        if index_stats:
            print(f"\n{'Index Name':<40} {'Scans':<10} {'Tuples Read':<15} {'Tuples Fetched':<15}")
            print("-" * 80)
            for row in index_stats:
                print(f"{row['indexname']:<40} {row['scans']:<10} {row['tuples_read']:<15} {row['tuples_fetched']:<15}")
        else:
            print("No index usage statistics available (run some queries first)")
    except Exception as e:
        print(f"Error fetching index stats: {e}")
    
    # Summary
    print("\n" + "="*60)
    print("PERFORMANCE SUMMARY")
    print("="*60)
    
    passed = sum(1 for r in results if r.get('status') == 'PASS')
    slow = sum(1 for r in results if r.get('status') == 'SLOW')
    failed = sum(1 for r in results if r.get('status') == 'FAIL')
    
    successful_results = [r for r in results if 'total_time_ms' in r]
    if successful_results:
        avg_time = sum(r['total_time_ms'] for r in successful_results) / len(successful_results)
    else:
        avg_time = 0
    
    print(f"\nTotal Queries Tested: {len(results)}")
    print(f"Passed (< 200ms): {passed}")
    print(f"Slow (>= 200ms): {slow}")
    print(f"Failed: {failed}")
    
    if successful_results:
        print(f"Average Query Time: {avg_time:.2f} ms")
    else:
        print("No successful queries to calculate average")
    
    # Save results
    output = {
        'timestamp': datetime.now().isoformat(),
        'summary': {
            'total': len(results),
            'passed': passed,
            'slow': slow,
            'failed': failed,
            'avg_time_ms': round(avg_time, 2) if successful_results else 0
        },
        'results': results
    }
    
    with open('performance_results.json', 'w') as f:
        json.dump(output, f, indent=2)
    
    print(f"\n✅ Results saved to performance_results.json")
    
    cursor.close()
    conn.close()

if __name__ == '__main__':
    main()