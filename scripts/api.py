from flask import Flask, request, jsonify
from flask_cors import CORS
from db_connection import get_cursor
import traceback

app = Flask(__name__)
CORS(app)

def handle_error(error):
    """Standard error response"""
    return jsonify({
        'error': str(error),
        'success': False
    }), 500

# FEATURE 1: MULTI-CRITERIA SEARCH

@app.route('/api/search', methods=['GET'])
def search_books():
    """Search books with multiple filters"""
    try:
        title = request.args.get('title', '').strip()
        isbn = request.args.get('isbn', '').strip()
        publisher = request.args.get('publisher', '').strip()
        year_min = request.args.get('year_min', type=int)
        year_max = request.args.get('year_max', type=int)
        format_type = request.args.get('format', '').strip()
        page = max(1, request.args.get('page', 1, type=int))
        per_page = min(100, max(1, request.args.get('per_page', 50, type=int)))
        
        offset = (page - 1) * per_page
        
        query = """
            SELECT 
                e.edition_id,
                e.title,
                e.subtitle,
                e.publish_year,
                e.physical_format,
                e.number_of_pages,
                array_agg(DISTINCT p.name) FILTER (WHERE p.name IS NOT NULL) as publishers,
                array_agg(DISTINCT i.isbn_value) FILTER (WHERE i.isbn_value IS NOT NULL) as isbns
            FROM edition e
            LEFT JOIN edition_publisher ep ON e.edition_id = ep.edition_id
            LEFT JOIN publisher p ON ep.publisher_id = p.publisher_id
            LEFT JOIN isbn i ON e.edition_id = i.edition_id
            WHERE 1=1
        """
        
        params = []
        
        if title:
            query += " AND e.title ILIKE %s"
            params.append(f"%{title}%")
        
        if isbn:
            query += " AND EXISTS (SELECT 1 FROM isbn WHERE edition_id = e.edition_id AND isbn_value = %s)"
            params.append(isbn)
        
        if publisher:
            query += """ AND EXISTS (
                SELECT 1 FROM edition_publisher ep2 
                JOIN publisher p2 ON ep2.publisher_id = p2.publisher_id 
                WHERE ep2.edition_id = e.edition_id AND p2.name ILIKE %s
            )"""
            params.append(f"%{publisher}%")
        
        if year_min:
            query += " AND e.publish_year >= %s"
            params.append(year_min)
        
        if year_max:
            query += " AND e.publish_year <= %s"
            params.append(year_max)
        
        if format_type:
            query += " AND e.physical_format = %s"
            params.append(format_type)
        
        query += """
            GROUP BY e.edition_id, e.title, e.subtitle, e.publish_year, 
                     e.physical_format, e.number_of_pages
            ORDER BY e.publish_year DESC NULLS LAST, e.title
            LIMIT %s OFFSET %s
        """
        params.extend([per_page, offset])
        
        with get_cursor() as cursor:
            cursor.execute(query, params)
            results = cursor.fetchall()
            
            return jsonify({
                'success': True,
                'results': results,
                'page': page,
                'per_page': per_page,
                'count': len(results)
            })
            
    except Exception as e:
        print(f"Error in search: {e}")
        traceback.print_exc()
        return handle_error(e)

# FEATURE 2: ISBN LOOKUP & EDITION GROUPING

@app.route('/api/isbn/<isbn>', methods=['GET'])
def lookup_isbn(isbn):
    try:
        with get_cursor() as cursor:
            cursor.execute("""
                SELECT e.edition_id, e.work_id, e.title
                FROM isbn i
                JOIN edition e ON i.edition_id = e.edition_id
                WHERE i.isbn_value = %s
                LIMIT 1
            """, [isbn])
            
            result = cursor.fetchone()
            
            if not result:
                return jsonify({
                    'success': False,
                    'error': 'ISBN not found'
                }), 404
            
            work_id = result['work_id']
            
            if not work_id:
                return jsonify({
                    'success': True,
                    'isbn': isbn,
                    'work_id': None,
                    'edition_count': 1,
                    'editions': [result]
                })
            
            cursor.execute("""
                SELECT 
                    e.edition_id,
                    e.title,
                    e.subtitle,
                    e.publish_year,
                    e.physical_format,
                    e.number_of_pages,
                    e.edition_name,
                    array_agg(DISTINCT p.name) FILTER (WHERE p.name IS NOT NULL) as publishers,
                    array_agg(DISTINCT i.isbn_value) FILTER (WHERE i.isbn_value IS NOT NULL) as isbns
                FROM edition e
                LEFT JOIN edition_publisher ep ON e.edition_id = ep.edition_id
                LEFT JOIN publisher p ON ep.publisher_id = p.publisher_id
                LEFT JOIN isbn i ON e.edition_id = i.edition_id
                WHERE e.work_id = %s
                GROUP BY e.edition_id
                ORDER BY e.publish_year DESC NULLS LAST
                LIMIT 100
            """, [work_id])
            
            editions = cursor.fetchall()
            
            return jsonify({
                'success': True,
                'isbn': isbn,
                'work_id': work_id,
                'edition_count': len(editions),
                'editions': editions
            })
            
    except Exception as e:
        print(f"Error in ISBN lookup: {e}")
        traceback.print_exc()
        return handle_error(e)

# FEATURE 3: ANALYTICS

@app.route('/api/analytics/publishers', methods=['GET'])
def publisher_analytics():
    try:
        min_editions = request.args.get('min_editions', 10, type=int)
        limit = min(100, max(1, request.args.get('limit', 50, type=int)))
        
        with get_cursor() as cursor:
            cursor.execute("""
                SELECT 
                    p.publisher_id,
                    p.name as publisher,
                    COUNT(DISTINCT ep.edition_id) as total_editions,
                    COUNT(DISTINCT e.work_id) as unique_works,
                    ROUND(AVG(e.number_of_pages), 0) as avg_pages,
                    MIN(e.publish_year) as first_year,
                    MAX(e.publish_year) as latest_year,
                    COUNT(DISTINCT e.physical_format) as format_count
                FROM publisher p
                JOIN edition_publisher ep ON p.publisher_id = ep.publisher_id
                JOIN edition e ON ep.edition_id = e.edition_id
                WHERE e.publish_year IS NOT NULL
                GROUP BY p.publisher_id, p.name
                HAVING COUNT(DISTINCT ep.edition_id) >= %s
                ORDER BY total_editions DESC
                LIMIT %s
            """, [min_editions, limit])
            
            publishers = cursor.fetchall()
            
            return jsonify({
                'success': True,
                'publishers': publishers,
                'count': len(publishers)
            })
            
    except Exception as e:
        print(f"Error in publisher analytics: {e}")
        traceback.print_exc()
        return handle_error(e)

@app.route('/api/analytics/advanced', methods=['GET'])
def advanced_analytics():
    try:
        with get_cursor() as cursor:
            cursor.execute("SELECT decade, count FROM analytics_cache ORDER BY decade")
            by_decade = cursor.fetchall()
            cursor.execute("SELECT * FROM year_stats_cache")
            year_stats = cursor.fetchone()

            return jsonify({
                'success': True,
                'by_decade': by_decade,
                'by_year': [],
                'year_stats': year_stats
            })

    except Exception as e:
        traceback.print_exc()
        return handle_error(e)

# FEATURE 4: AUTHOR COLLABORATION

@app.route('/api/author-collaboration', methods=['GET'])
def author_collaboration():
    try:
        with get_cursor() as cursor:
            # Check if materialized views exist
            cursor.execute("""
                SELECT COUNT(*) FROM pg_matviews 
                WHERE matviewname IN ('author_pairs', 'collaborative_authors')
            """)
            mv_count = cursor.fetchone()['count']
            
            if mv_count < 2:
                return jsonify({
                    'success': False,
                    'error': 'Materialized views not created. Run setup first.'
                }), 500
            
            cursor.execute("""
                SELECT 
                    author1_name,
                    author2_name,
                    shared_works
                FROM author_pairs
                ORDER BY shared_works DESC
                LIMIT 50
            """)
            top_pairs = cursor.fetchall()
            
            cursor.execute("""
                SELECT 
                    name,
                    unique_collaborators,
                    collaborative_works,
                    total_works,
                    ROUND(collaborative_works::numeric / NULLIF(total_works, 0) * 100, 1) as collab_percentage
                FROM collaborative_authors
                ORDER BY unique_collaborators DESC
                LIMIT 50
            """)
            top_collaborators = cursor.fetchall()
            
            cursor.execute("""
                SELECT 
                    (SELECT COUNT(*) FROM author_pairs) as total_pairs,
                    (SELECT COUNT(*) FROM collaborative_authors) as total_collaborative_authors,
                    (SELECT MAX(shared_works) FROM author_pairs) as max_shared_works,
                    (SELECT MAX(unique_collaborators) FROM collaborative_authors) as max_collaborators
            """)
            stats = cursor.fetchone()
            
            return jsonify({
                'success': True,
                'top_pairs': top_pairs,
                'top_collaborators': top_collaborators,
                'stats': stats
            })
            
    except Exception as e:
        print(f"Error in collaboration: {e}")
        traceback.print_exc()
        return handle_error(e)
    
# FEATURE 5: COMMUNITY READING TRENDS 

@app.route('/api/community/trending', methods=['GET'])
def trending_books():
    """Get trending books - FAST version (no complex joins)"""
    try:
        days = request.args.get('days', 365, type=int)
        shelf = request.args.get('shelf', 'Want to Read')
        limit = min(50, max(1, request.args.get('limit', 20, type=int)))
        
        with get_cursor() as cursor:
            # Step 1: Get trending books (simple query)
            cursor.execute("""
                SELECT 
                    w.work_id,
                    w.title,
                    COUNT(*) as additions
                FROM reading_log rl
                JOIN work w ON rl.work_id = w.work_id
                WHERE rl.shelf = %s
                  AND rl.shelved_at >= CURRENT_DATE - %s
                GROUP BY w.work_id, w.title
                HAVING COUNT(*) >= 3
                ORDER BY additions DESC
                LIMIT %s
            """, [shelf, days, limit])
            
            trending = cursor.fetchall()
            
            if not trending:
                return jsonify({
                    'success': True,
                    'trending': [],
                    'time_window_days': days,
                    'shelf': shelf
                })
            
            # Step 2: Get ratings for these specific works only
            work_ids = [t['work_id'] for t in trending]
            placeholders = ','.join(['%s'] * len(work_ids))
            
            cursor.execute(f"""
                SELECT 
                    work_id,
                    ROUND(AVG(rating), 2) as avg_rating,
                    COUNT(*) as rating_count
                FROM rating
                WHERE work_id IN ({placeholders})
                GROUP BY work_id
            """, work_ids)
            
            ratings_map = {r['work_id']: r for r in cursor.fetchall()}
            
            # Step 3: Get read counts for these works only
            cursor.execute(f"""
                SELECT 
                    work_id,
                    COUNT(*) as reads
                FROM reading_log
                WHERE work_id IN ({placeholders})
                  AND shelf = 'Already Read'
                GROUP BY work_id
            """, work_ids)
            
            reads_map = {r['work_id']: r['reads'] for r in cursor.fetchall()}
            
            # Step 4: Combine results
            for book in trending:
                work_id = book['work_id']
                rating_data = ratings_map.get(work_id, {})
                book['avg_rating'] = rating_data.get('avg_rating')
                book['rating_count'] = rating_data.get('rating_count', 0)
                book['reads'] = reads_map.get(work_id, 0)
            
            return jsonify({
                'success': True,
                'trending': trending,
                'time_window_days': days,
                'shelf': shelf
            })
            
    except Exception as e:
        print(f"Error in trending: {e}")
        traceback.print_exc()
        return handle_error(e)

@app.route('/api/community/underrated', methods=['GET'])
def underrated_gems():
    """Find underrated gems - FAST version"""
    try:
        limit = min(50, max(1, request.args.get('limit', 20, type=int)))
        
        with get_cursor() as cursor:
            # Step 1: Find highly rated works
            cursor.execute("""
                SELECT 
                    r.work_id,
                    w.title,
                    ROUND(AVG(r.rating), 2) as avg_rating,
                    COUNT(*) as rating_count
                FROM rating r
                JOIN work w ON r.work_id = w.work_id
                GROUP BY r.work_id, w.title
                HAVING AVG(r.rating) >= 4.5
                  AND COUNT(*) BETWEEN 5 AND 50
                ORDER BY avg_rating DESC, rating_count ASC
                LIMIT %s
            """, [limit])
            
            gems = cursor.fetchall()
            
            if not gems:
                return jsonify({
                    'success': True,
                    'underrated_gems': []
                })
            
            # Step 2: Get read counts only for these works
            work_ids = [g['work_id'] for g in gems]
            placeholders = ','.join(['%s'] * len(work_ids))
            
            cursor.execute(f"""
                SELECT 
                    work_id,
                    COUNT(*) as reads
                FROM reading_log
                WHERE work_id IN ({placeholders})
                  AND shelf = 'Already Read'
                GROUP BY work_id
            """, work_ids)
            
            reads_map = {r['work_id']: r['reads'] for r in cursor.fetchall()}
            
            # Step 3: Add reads to results
            for gem in gems:
                gem['reads'] = reads_map.get(gem['work_id'], 0)
            
            return jsonify({
                'success': True,
                'underrated_gems': gems
            })
            
    except Exception as e:
        print(f"Error finding underrated: {e}")
        traceback.print_exc()
        return handle_error(e)

@app.route('/api/community/stats', methods=['GET'])
def community_stats():
    """Get overall community statistics - FAST"""
    try:
        with get_cursor() as cursor:
            # Separate simple queries (no subqueries)
            cursor.execute("SELECT COUNT(*) as count FROM rating")
            total_ratings = cursor.fetchone()['count']
            
            cursor.execute("SELECT COUNT(*) as count FROM reading_log")
            total_logs = cursor.fetchone()['count']
            
            cursor.execute("SELECT COUNT(DISTINCT work_id) as count FROM rating")
            rated_works = cursor.fetchone()['count']
            
            cursor.execute("SELECT ROUND(AVG(rating), 2) as avg FROM rating")
            global_avg = cursor.fetchone()['avg']
            
            return jsonify({
                'success': True,
                'overall': {
                    'total_ratings': total_ratings,
                    'total_logs': total_logs,
                    'rated_works': rated_works,
                    'global_avg_rating': global_avg
                }
            })
            
    except Exception as e:
        print(f"Error getting community stats: {e}")
        traceback.print_exc()
        return handle_error(e)

# ============================================================
# RUN SERVER
# ============================================================

if __name__ == '__main__':
   
    
    app.run(debug=True, port=5001)