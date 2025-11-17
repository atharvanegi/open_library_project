from flask import Flask, request, jsonify
from flask_cors import CORS
from db_connection import get_cursor
import traceback

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend

# ============================================================
# HELPER FUNCTIONS
# ============================================================

def handle_error(error):
    """Standard error response"""
    return jsonify({
        'error': str(error),
        'success': False
    }), 500

# ============================================================
# FEATURE 0: HEALTH CHECK
# ============================================================

@app.route('/api/health', methods=['GET'])
def health_check():
    """Check if API and database are working"""
    try:
        with get_cursor() as cursor:
            cursor.execute("SELECT COUNT(*) as count FROM edition")
            result = cursor.fetchone()
            
            return jsonify({
                'status': 'healthy',
                'database': 'connected',
                'total_editions': result['count']
            })
    except Exception as e:
        return handle_error(e)

# ============================================================
# FEATURE 1: MULTI-CRITERIA SEARCH
# ============================================================

@app.route('/api/search', methods=['GET'])
def search_books():
    """
    Search books with multiple filters
    Query params:
        - title: Book title (partial match)
        - isbn: ISBN (exact match)
        - publisher: Publisher name (partial match)
        - year_min: Minimum publication year
        - year_max: Maximum publication year
        - format: Physical format
        - page: Page number (default: 1)
        - per_page: Results per page (default: 50, max: 100)
    """
    try:
        # Get query parameters
        title = request.args.get('title', '').strip()
        isbn = request.args.get('isbn', '').strip()
        publisher = request.args.get('publisher', '').strip()
        year_min = request.args.get('year_min', type=int)
        year_max = request.args.get('year_max', type=int)
        format_type = request.args.get('format', '').strip()
        page = max(1, request.args.get('page', 1, type=int))
        per_page = min(100, max(1, request.args.get('per_page', 50, type=int)))
        
        offset = (page - 1) * per_page
        
        # Build dynamic query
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
        
        # Add filters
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
        
        # Execute query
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

# ============================================================
# FEATURE 2: ISBN LOOKUP & EDITION GROUPING
# ============================================================

@app.route('/api/isbn/<isbn>', methods=['GET'])
def lookup_isbn(isbn):
    """
    Look up book by ISBN and return all editions of same work
    Path param:
        - isbn: ISBN-10 or ISBN-13
    """
    try:
        with get_cursor() as cursor:
            # Find edition by ISBN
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
                # No work_id, just return this edition
                return jsonify({
                    'success': True,
                    'isbn': isbn,
                    'work_id': None,
                    'edition_count': 1,
                    'editions': [result]
                })
            
            # Get all editions of this work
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

# ============================================================
# FEATURE 3: PUBLISHER STATISTICS
# ============================================================

@app.route('/api/analytics/publishers', methods=['GET'])
def publisher_analytics():
    """
    Get publisher statistics
    Query params:
        - min_editions: Minimum editions (default: 10)
        - limit: Max results (default: 50, max: 100)
    """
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

@app.route('/api/analytics/formats', methods=['GET'])
def format_distribution():
    """Get distribution of physical formats"""
    try:
        with get_cursor() as cursor:
            cursor.execute("""
                SELECT 
                    physical_format,
                    COUNT(*) as count,
                    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) as percentage
                FROM edition
                WHERE physical_format IS NOT NULL
                GROUP BY physical_format
                ORDER BY count DESC
                LIMIT 20
            """)
            
            formats = cursor.fetchall()
            
            return jsonify({
                'success': True,
                'formats': formats
            })
            
    except Exception as e:
        print(f"Error in format distribution: {e}")
        return handle_error(e)

# ============================================================
# FEATURE 4: SUBJECT/GENRE ANALYSIS
# ============================================================

@app.route('/api/analytics/subjects', methods=['GET'])
def subject_analytics():
    """
    Get subject/genre statistics
    Query params:
        - min_books: Minimum books (default: 100)
        - limit: Max results (default: 50, max: 100)
    """
    try:
        min_books = request.args.get('min_books', 100, type=int)
        limit = min(100, max(1, request.args.get('limit', 50, type=int)))
        
        with get_cursor() as cursor:
            cursor.execute("""
                SELECT 
                    s.subject_id,
                    s.name as subject,
                    COUNT(DISTINCT es.edition_id) as edition_count,
                    COUNT(DISTINCT e.work_id) as work_count,
                    ROUND(AVG(e.number_of_pages), 0) as avg_pages,
                    MIN(e.publish_year) as earliest_year,
                    MAX(e.publish_year) as latest_year
                FROM subject s
                JOIN edition_subject es ON s.subject_id = es.subject_id
                JOIN edition e ON es.edition_id = e.edition_id
                GROUP BY s.subject_id, s.name
                HAVING COUNT(DISTINCT es.edition_id) >= %s
                ORDER BY edition_count DESC
                LIMIT %s
            """, [min_books, limit])
            
            subjects = cursor.fetchall()
            
            return jsonify({
                'success': True,
                'subjects': subjects,
                'count': len(subjects)
            })
            
    except Exception as e:
        print(f"Error in subject analytics: {e}")
        traceback.print_exc()
        return handle_error(e)

@app.route('/api/subjects/<int:subject_id>/books', methods=['GET'])
def books_by_subject(subject_id):
    """
    Get books for a specific subject
    Path param:
        - subject_id: Subject ID
    Query params:
        - page, per_page: Pagination
    """
    try:
        page = max(1, request.args.get('page', 1, type=int))
        per_page = min(100, max(1, request.args.get('per_page', 50, type=int)))
        offset = (page - 1) * per_page
        
        with get_cursor() as cursor:
            # Get subject name
            cursor.execute("SELECT name FROM subject WHERE subject_id = %s", [subject_id])
            subject = cursor.fetchone()
            
            if not subject:
                return jsonify({
                    'success': False,
                    'error': 'Subject not found'
                }), 404
            
            # Get books
            cursor.execute("""
                SELECT 
                    e.edition_id,
                    e.title,
                    e.publish_year,
                    e.physical_format,
                    e.number_of_pages,
                    array_agg(DISTINCT p.name) FILTER (WHERE p.name IS NOT NULL) as publishers
                FROM edition e
                JOIN edition_subject es ON e.edition_id = es.edition_id
                LEFT JOIN edition_publisher ep ON e.edition_id = ep.edition_id
                LEFT JOIN publisher p ON ep.publisher_id = p.publisher_id
                WHERE es.subject_id = %s
                GROUP BY e.edition_id
                ORDER BY e.publish_year DESC NULLS LAST
                LIMIT %s OFFSET %s
            """, [subject_id, per_page, offset])
            
            books = cursor.fetchall()
            
            return jsonify({
                'success': True,
                'subject': subject['name'],
                'subject_id': subject_id,
                'books': books,
                'page': page,
                'per_page': per_page,
                'count': len(books)
            })
            
    except Exception as e:
        print(f"Error in books by subject: {e}")
        traceback.print_exc()
        return handle_error(e)

# ============================================================
# FEATURE 5: EDITION COMPARISON
# ============================================================

@app.route('/api/works/<path:work_id>/editions', methods=['GET'])
def compare_editions(work_id):
    """
    Compare all editions of a work
    Path param:
        - work_id: Work ID (e.g., /works/OL262758W)
    """
    try:
        with get_cursor() as cursor:
            # Get all editions
            cursor.execute("""
                SELECT 
                    e.edition_id,
                    e.title,
                    e.subtitle,
                    e.publish_year,
                    e.physical_format,
                    e.number_of_pages,
                    e.edition_name,
                    e.publish_country,
                    array_agg(DISTINCT p.name) FILTER (WHERE p.name IS NOT NULL) as publishers,
                    array_agg(DISTINCT l.name) FILTER (WHERE l.name IS NOT NULL) as languages,
                    array_agg(DISTINCT i.isbn_value) FILTER (WHERE i.isbn_value IS NOT NULL) as isbns
                FROM edition e
                LEFT JOIN edition_publisher ep ON e.edition_id = ep.edition_id
                LEFT JOIN publisher p ON ep.publisher_id = p.publisher_id
                LEFT JOIN edition_language el ON e.edition_id = el.edition_id
                LEFT JOIN language l ON el.language_code = l.language_code
                LEFT JOIN isbn i ON e.edition_id = i.edition_id
                WHERE e.work_id = %s
                GROUP BY e.edition_id
                ORDER BY e.publish_year DESC NULLS LAST
            """, [work_id])
            
            editions = cursor.fetchall()
            
            if not editions:
                return jsonify({
                    'success': False,
                    'error': 'Work not found'
                }), 404
            
            # Calculate summary statistics
            years = [e['publish_year'] for e in editions if e['publish_year']]
            pages = [e['number_of_pages'] for e in editions if e['number_of_pages']]
            formats = list(set([e['physical_format'] for e in editions if e['physical_format']]))
            
            all_languages = []
            for e in editions:
                if e['languages']:
                    all_languages.extend(e['languages'])
            unique_languages = list(set(all_languages))
            
            summary = {
                'total_editions': len(editions),
                'year_range': [min(years), max(years)] if years else None,
                'avg_pages': round(sum(pages) / len(pages)) if pages else None,
                'formats': formats,
                'languages': unique_languages,
                'representative_title': editions[0]['title'] if editions else None
            }
            
            return jsonify({
                'success': True,
                'work_id': work_id,
                'editions': editions,
                'summary': summary
            })
            
    except Exception as e:
        print(f"Error in edition comparison: {e}")
        traceback.print_exc()
        return handle_error(e)


    # Add to scripts/api.py - Advanced Analytics Endpoint

# ============================================================
# RUN SERVER
# ============================================================

# Add to scripts/api.py - Advanced Analytics Endpoint
@app.route('/api/analytics/advanced', methods=['GET'])
def advanced_analytics():
    """
    Get advanced analytics data
    - Publications per decade
    - Top publisher-subject combinations
    - Format statistics
    """
    try:
        with get_cursor() as cursor:
            # 1. Publications by decade
            cursor.execute("""
                SELECT 
                    FLOOR(publish_year / 10) * 10 as decade,
                    COUNT(*) as count
                FROM edition
                WHERE publish_year IS NOT NULL 
                  AND publish_year >= 1900
                GROUP BY decade
                ORDER BY decade
            """)
            by_decade = cursor.fetchall()

            # 2. Top publisher-subject combinations
            cursor.execute("""
                SELECT 
                    p.name as publisher,
                    s.name as subject,
                    COUNT(*) as books
                FROM edition e
                JOIN edition_publisher ep ON e.edition_id = ep.edition_id
                JOIN publisher p ON ep.publisher_id = p.publisher_id
                JOIN edition_subject es ON e.edition_id = es.edition_id
                JOIN subject s ON es.subject_id = s.subject_id
                GROUP BY p.name, s.name
                HAVING COUNT(*) >= 10
                ORDER BY books DESC
                LIMIT 10
            """)
            publisher_subjects = cursor.fetchall()

            # 3. Format quality metrics (avg pages by format)
            cursor.execute("""
                SELECT 
                    physical_format,
                    COUNT(*) as count,
                    ROUND(AVG(number_of_pages), 0) as avg_pages,
                    MIN(number_of_pages) as min_pages,
                    MAX(number_of_pages) as max_pages
                FROM edition
                WHERE physical_format IS NOT NULL 
                  AND number_of_pages IS NOT NULL
                  AND number_of_pages > 0
                GROUP BY physical_format
                HAVING COUNT(*) >= 10
                ORDER BY count DESC
                LIMIT 10
            """)
            format_metrics = cursor.fetchall()

            # 4. Year range statistics
            cursor.execute("""
                SELECT 
                    MIN(publish_year) as earliest_year,
                    MAX(publish_year) as latest_year,
                    COUNT(DISTINCT publish_year) as unique_years,
                    COUNT(*) as total_books
                FROM edition
                WHERE publish_year IS NOT NULL
            """)
            year_stats = cursor.fetchone()

            return jsonify({
                'success': True,
                'by_decade': by_decade,
                'publisher_subjects': publisher_subjects,
                'format_metrics': format_metrics,
                'year_stats': year_stats
            })

    except Exception as e:
        print(f"Error in advanced analytics: {e}")
        traceback.print_exc()
        return handle_error(e)

# ============================================================
# FEATURE 4: AUTHOR INTELLIGENCE
# ============================================================

@app.route('/api/authors/search', methods=['GET'])
def search_authors():
    """Search authors by name"""
    try:
        query = request.args.get('q', '').strip()
        limit = min(50, max(1, request.args.get('limit', 20, type=int)))
        
        if not query:
            return jsonify({'success': False, 'error': 'Query required'}), 400
        
        with get_cursor() as cursor:
            cursor.execute("""
                SELECT 
                    a.author_id,
                    a.author_key,
                    a.name,
                    a.birth_date,
                    a.death_date,
                    COUNT(DISTINCT wa.work_id) as work_count,
                    COUNT(DISTINCT e.edition_id) as edition_count
                FROM author a
                LEFT JOIN work_author wa ON a.author_id = wa.author_id
                LEFT JOIN work w ON wa.work_id = w.work_id
                LEFT JOIN edition e ON w.work_id = e.work_id
                WHERE a.name ILIKE %s
                GROUP BY a.author_id, a.name, a.birth_date, a.death_date
                ORDER BY work_count DESC, a.name
                LIMIT %s
            """, [f'%{query}%', limit])
            
            authors = cursor.fetchall()
            
            return jsonify({
                'success': True,
                'authors': authors,
                'count': len(authors)
            })
            
    except Exception as e:
        print(f"Error in author search: {e}")
        traceback.print_exc()
        return handle_error(e)

@app.route('/api/authors/prolific', methods=['GET'])
def prolific_authors():
    """Get most prolific authors"""
    try:
        limit = min(100, max(1, request.args.get('limit', 50, type=int)))
        min_works = request.args.get('min_works', 1, type=int)
        
        with get_cursor() as cursor:
            cursor.execute("""
                SELECT 
                    a.author_id,
                    a.name,
                    a.birth_date,
                    a.death_date,
                    COUNT(DISTINCT wa.work_id) as work_count,
                    COUNT(DISTINCT e.edition_id) as edition_count,
                    MIN(e.publish_year) as first_year,
                    MAX(e.publish_year) as latest_year
                FROM author a
                JOIN work_author wa ON a.author_id = wa.author_id
                JOIN work w ON wa.work_id = w.work_id
                LEFT JOIN edition e ON w.work_id = e.work_id
                GROUP BY a.author_id, a.name, a.birth_date, a.death_date
                HAVING COUNT(DISTINCT wa.work_id) >= %s
                ORDER BY work_count DESC, edition_count DESC
                LIMIT %s
            """, [min_works, limit])
            
            authors = cursor.fetchall()
            
            return jsonify({
                'success': True,
                'authors': authors,
                'count': len(authors)
            })
            
    except Exception as e:
        print(f"Error in prolific authors: {e}")
        traceback.print_exc()
        return handle_error(e)

@app.route('/api/authors/<int:author_id>', methods=['GET'])
def author_details(author_id):
    """Get detailed author information"""
    try:
        with get_cursor() as cursor:
            cursor.execute("""
                SELECT 
                    a.author_id,
                    a.author_key,
                    a.name,
                    a.birth_date,
                    a.death_date,
                    a.bio,
                    COUNT(DISTINCT wa.work_id) as total_works,
                    COUNT(DISTINCT e.edition_id) as total_editions
                FROM author a
                LEFT JOIN work_author wa ON a.author_id = wa.author_id
                LEFT JOIN work w ON wa.work_id = w.work_id
                LEFT JOIN edition e ON w.work_id = e.work_id
                WHERE a.author_id = %s
                GROUP BY a.author_id
            """, [author_id])
            
            author = cursor.fetchone()
            
            if not author:
                return jsonify({'success': False, 'error': 'Author not found'}), 404
            
            cursor.execute("""
                SELECT 
                    FLOOR(e.publish_year / 10) * 10 as decade,
                    COUNT(DISTINCT e.edition_id) as edition_count
                FROM author a
                JOIN work_author wa ON a.author_id = wa.author_id
                JOIN work w ON wa.work_id = w.work_id
                JOIN edition e ON w.work_id = e.work_id
                WHERE a.author_id = %s 
                  AND e.publish_year IS NOT NULL
                GROUP BY decade
                ORDER BY decade
            """, [author_id])
            
            timeline = cursor.fetchall()
            
            cursor.execute("""
                SELECT 
                    w.work_id,
                    w.title,
                    MIN(e.publish_year) as first_published,
                    COUNT(DISTINCT e.edition_id) as edition_count
                FROM author a
                JOIN work_author wa ON a.author_id = wa.author_id
                JOIN work w ON wa.work_id = w.work_id
                LEFT JOIN edition e ON w.work_id = e.work_id
                WHERE a.author_id = %s
                GROUP BY w.work_id, w.title
                ORDER BY first_published DESC
                LIMIT 10
            """, [author_id])
            
            works = cursor.fetchall()
            
            return jsonify({
                'success': True,
                'author': author,
                'timeline': timeline,
                'works': works
            })
            
    except Exception as e:
        print(f"Error in author details: {e}")
        traceback.print_exc()
        return handle_error(e)

@app.route('/api/authors/collaborative', methods=['GET'])
def collaborative_works():
    """Get books with multiple authors"""
    try:
        limit = min(100, max(1, request.args.get('limit', 50, type=int)))
        min_authors = request.args.get('min_authors', 1, type=int)
        
        with get_cursor() as cursor:
            cursor.execute("""
                SELECT 
                    w.work_id,
                    w.title,
                    MIN(e.publish_year) as first_published,
                    COUNT(DISTINCT wa.author_id) as author_count,
                    array_agg(DISTINCT a.name ORDER BY a.name) as authors,
                    COUNT(DISTINCT e.edition_id) as edition_count
                FROM work w
                JOIN work_author wa ON w.work_id = wa.work_id
                JOIN author a ON wa.author_id = a.author_id
                LEFT JOIN edition e ON w.work_id = e.work_id
                GROUP BY w.work_id, w.title
                HAVING COUNT(DISTINCT wa.author_id) >= %s
                ORDER BY author_count DESC, first_published DESC
                LIMIT %s
            """, [min_authors, limit])
            
            works = cursor.fetchall()
            
            return jsonify({
                'success': True,
                'works': works,
                'count': len(works)
            })
            
    except Exception as e:
        print(f"Error in collaborative works: {e}")
        traceback.print_exc()
        return handle_error(e)

# ============================================================
# FEATURE 5: COMMUNITY READING TRENDS
# ============================================================

@app.route('/api/community/trending', methods=['GET'])
def trending_books():
    """
    Get trending books (most added to shelves recently)
    Query params:
        - days: Time window (default: 30)
        - shelf: Shelf type (default: 'Want to Read')
        - limit: Max results (default: 20)
    """
    try:
        days = request.args.get('days', 30, type=int)
        shelf = request.args.get('shelf', 'Want to Read')
        limit = min(50, max(1, request.args.get('limit', 20, type=int)))
        
        with get_cursor() as cursor:
            cursor.execute("""
                SELECT 
                    w.work_id,
                    e.title,
                    COUNT(*) as add_count,
                    AVG(r.rating) as avg_rating,
                    COUNT(DISTINCT r.rating_id) as rating_count
                FROM reading_log rl
                JOIN work w ON rl.work_id = w.work_id
                LEFT JOIN edition e ON w.work_id = e.work_id
                LEFT JOIN rating r ON w.work_id = r.work_id
                WHERE rl.shelf = %s
                  AND rl.shelved_at >= CURRENT_DATE - INTERVAL '%s days'
                GROUP BY w.work_id, e.title
                HAVING COUNT(*) >= 5
                ORDER BY add_count DESC
                LIMIT %s
            """, [shelf, days, limit])
            
            results = cursor.fetchall()
            
            return jsonify({
                'success': True,
                'trending': results,
                'time_window_days': days,
                'shelf': shelf
            })
            
    except Exception as e:
        print(f"Error in trending: {e}")
        traceback.print_exc()
        return handle_error(e)

@app.route('/api/community/ratings/<path:work_id>', methods=['GET'])
def work_ratings(work_id):
    """Get rating distribution for a work"""
    try:
        with get_cursor() as cursor:
            # Overall stats
            cursor.execute("""
                SELECT 
                    COUNT(*) as total_ratings,
                    ROUND(AVG(rating), 2) as avg_rating,
                    MIN(rated_at) as first_rated,
                    MAX(rated_at) as last_rated
                FROM rating
                WHERE work_id = %s
            """, [work_id])
            
            stats = cursor.fetchone()
            
            if not stats or stats['total_ratings'] == 0:
                return jsonify({
                    'success': False,
                    'error': 'No ratings found for this work'
                }), 404
            
            # Rating distribution
            cursor.execute("""
                SELECT 
                    rating,
                    COUNT(*) as count,
                    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 1) as percentage
                FROM rating
                WHERE work_id = %s
                GROUP BY rating
                ORDER BY rating DESC
            """, [work_id])
            
            distribution = cursor.fetchall()
            
            # Reading shelf stats
            cursor.execute("""
                SELECT 
                    shelf,
                    COUNT(*) as count
                FROM reading_log
                WHERE work_id = %s
                GROUP BY shelf
            """, [work_id])
            
            shelf_stats = cursor.fetchall()
            
            return jsonify({
                'success': True,
                'work_id': work_id,
                'stats': stats,
                'distribution': distribution,
                'shelves': shelf_stats
            })
            
    except Exception as e:
        print(f"Error getting ratings: {e}")
        traceback.print_exc()
        return handle_error(e)

@app.route('/api/community/underrated', methods=['GET'])
def underrated_gems():
    """
    Find underrated gems (high rating, low read count)
    """
    try:
        limit = min(50, max(1, request.args.get('limit', 20, type=int)))
        
        with get_cursor() as cursor:
            cursor.execute("""
                SELECT 
                    w.work_id,
                    e.title,
                    ROUND(AVG(r.rating), 2) as avg_rating,
                    COUNT(DISTINCT r.rating_id) as rating_count,
                    COUNT(DISTINCT rl.log_id) FILTER (WHERE rl.shelf = 'Already Read') as read_count
                FROM work w
                LEFT JOIN edition e ON w.work_id = e.work_id
                LEFT JOIN rating r ON w.work_id = r.work_id
                LEFT JOIN reading_log rl ON w.work_id = rl.work_id
                GROUP BY w.work_id, e.title
                HAVING AVG(r.rating) >= 4.0
                  AND COUNT(DISTINCT r.rating_id) >= 2
                  AND COUNT(DISTINCT rl.log_id) FILTER (WHERE rl.shelf = 'Already Read') <= 20
                ORDER BY avg_rating DESC, rating_count ASC
                LIMIT %s
            """, [limit])
            
            results = cursor.fetchall()
            
            return jsonify({
                'success': True,
                'underrated_gems': results
            })
            
    except Exception as e:
        print(f"Error finding underrated: {e}")
        traceback.print_exc()
        return handle_error(e)

@app.route('/api/community/stats', methods=['GET'])
def community_stats():
    """Get overall community statistics"""
    try:
        with get_cursor() as cursor:
            # Total counts
            cursor.execute("""
                SELECT 
                    (SELECT COUNT(*) FROM rating) as total_ratings,
                    (SELECT COUNT(*) FROM reading_log) as total_logs,
                    (SELECT COUNT(DISTINCT work_id) FROM rating) as rated_works,
                    (SELECT ROUND(AVG(rating), 2) FROM rating) as global_avg_rating
            """)
            
            stats = cursor.fetchone()
            
            # Activity by month (last 12 months)
            cursor.execute("""
                SELECT 
                    TO_CHAR(rated_at, 'YYYY-MM') as month,
                    COUNT(*) as rating_count
                FROM rating
                WHERE rated_at >= CURRENT_DATE - INTERVAL '12 months'
                GROUP BY month
                ORDER BY month
            """)
            
            monthly_activity = cursor.fetchall()
            
            # Top rated publishers
            cursor.execute("""
                SELECT 
                    p.name as publisher,
                    ROUND(AVG(r.rating), 2) as avg_rating,
                    COUNT(*) as rating_count
                FROM rating r
                JOIN edition e ON r.work_id = e.work_id
                JOIN edition_publisher ep ON e.edition_id = ep.edition_id
                JOIN publisher p ON ep.publisher_id = p.publisher_id
                GROUP BY p.name
                HAVING COUNT(*) >= 20
                ORDER BY avg_rating DESC
                LIMIT 10
            """)
            
            top_publishers = cursor.fetchall()
            
            return jsonify({
                'success': True,
                'overall': stats,
                'monthly_activity': monthly_activity,
                'top_publishers': top_publishers
            })
            
    except Exception as e:
        print(f"Error getting community stats: {e}")
        traceback.print_exc()
        return handle_error(e)


if __name__ == '__main__':
    print("ðŸš€ Starting Open Library API Server...")
    print("ðŸ“ Server running at: http://localhost:5000")
    print("ðŸ“– API Endpoints:")
    print("   GET /api/health")
    print("   GET /api/search")
    print("   GET /api/isbn/<isbn>")
    print("   GET /api/analytics/publishers")
    print("   GET /api/analytics/formats")
    print("   GET /api/analytics/subjects")
    print("   GET /api/subjects/<id>/books")
    print("   GET /api/works/<work_id>/editions")
    print("\nPress CTRL+C to stop\n")
    
    app.run(debug=True, port=5001)