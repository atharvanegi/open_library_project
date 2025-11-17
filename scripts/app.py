from flask import Flask, request, jsonify
from flask_cors import CORS
from db_connection import get_cursor
import traceback

app = Flask(__name__)
CORS(app)

def handle_error(error):
    return jsonify({'error': str(error), 'success': False}), 500


@app.route('/api/health', methods=['GET'])
def health_check():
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


@app.route('/api/search', methods=['GET'])
def search_books():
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
                e.edition_id, e.title, e.subtitle, e.publish_year,
                e.physical_format, e.number_of_pages,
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
            GROUP BY e.edition_id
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
        traceback.print_exc()
        return handle_error(e)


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
                return jsonify({'success': False, 'error': 'ISBN not found'}), 404

            work_id = result['work_id']
            if not work_id:
                return jsonify({'success': True, 'edition_count': 1, 'editions': [result]})

            cursor.execute("""
                SELECT 
                    e.edition_id, e.title, e.subtitle, e.publish_year,
                    e.physical_format, e.number_of_pages, e.edition_name,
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
                'work_id': work_id,
                'edition_count': len(editions),
                'editions': editions
            })
    except Exception as e:
        traceback.print_exc()
        return handle_error(e)


@app.route('/api/analytics/publishers', methods=['GET'])
def publisher_analytics():
    try:
        min_editions = request.args.get('min_editions', 10, type=int)
        limit = min(100, max(1, request.args.get('limit', 50, type=int)))

        with get_cursor() as cursor:
            cursor.execute("""
                SELECT 
                    p.publisher_id, p.name as publisher,
                    COUNT(DISTINCT ep.edition_id) as total_editions,
                    COUNT(DISTINCT e.work_id) as unique_works,
                    ROUND(AVG(e.number_of_pages), 0) as avg_pages,
                    MIN(e.publish_year) as first_year,
                    MAX(e.publish_year) as latest_year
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
            return jsonify({'success': True, 'publishers': publishers})
    except Exception as e:
        traceback.print_exc()
        return handle_error(e)


@app.route('/api/analytics/formats', methods=['GET'])
def format_distribution():
    try:
        with get_cursor() as cursor:
            cursor.execute("""
                SELECT 
                    physical_format, COUNT(*) as count,
                    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) as percentage
                FROM edition
                WHERE physical_format IS NOT NULL
                GROUP BY physical_format
                ORDER BY count DESC
                LIMIT 20
            """)
            formats = cursor.fetchall()
            return jsonify({'success': True, 'formats': formats})
    except Exception as e:
        return handle_error(e)


@app.route('/api/analytics/subjects', methods=['GET'])
def subject_analytics():
    try:
        min_books = request.args.get('min_books', 100, type=int)
        limit = min(100, max(1, request.args.get('limit', 50, type=int)))

        with get_cursor() as cursor:
            cursor.execute("""
                SELECT 
                    s.subject_id, s.name as subject,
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
            return jsonify({'success': True, 'subjects': subjects})
    except Exception as e:
        traceback.print_exc()
        return handle_error(e)


@app.route('/api/works/<path:work_id>/editions', methods=['GET'])
def compare_editions(work_id):
    try:
        with get_cursor() as cursor:
            cursor.execute("""
                SELECT 
                    e.edition_id, e.title, e.subtitle, e.publish_year,
                    e.physical_format, e.number_of_pages, e.edition_name,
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
                return jsonify({'success': False, 'error': 'Work not found'}), 404

            years = [e['publish_year'] for e in editions if e['publish_year']]
            pages = [e['number_of_pages'] for e in editions if e['number_of_pages']]
            formats = list({e['physical_format'] for e in editions if e['physical_format']})

            languages = []
            for e in editions:
                if e['languages']:
                    languages.extend(e['languages'])

            summary = {
                'total_editions': len(editions),
                'year_range': [min(years), max(years)] if years else None,
                'avg_pages': round(sum(pages) / len(pages)) if pages else None,
                'formats': formats,
                'languages': list(set(languages))
            }

            return jsonify({'success': True, 'work_id': work_id, 'editions': editions, 'summary': summary})
    except Exception as e:
        traceback.print_exc()
        return handle_error(e)


@app.route('/api/analytics/advanced', methods=['GET'])
def advanced_analytics():
    try:
        with get_cursor() as cursor:
            cursor.execute("""
                SELECT FLOOR(publish_year / 10) * 10 as decade, COUNT(*) as count
                FROM edition
                WHERE publish_year >= 1900
                GROUP BY decade
                ORDER BY decade
            """)
            by_decade = cursor.fetchall()

            cursor.execute("""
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
            """)
            publisher_subjects = cursor.fetchall()

            cursor.execute("""
                SELECT physical_format, COUNT(*) as count,
                       ROUND(AVG(number_of_pages), 0) as avg_pages,
                       MIN(number_of_pages) as min_pages,
                       MAX(number_of_pages) as max_pages
                FROM edition
                WHERE number_of_pages > 0
                GROUP BY physical_format
                HAVING COUNT(*) >= 10
                ORDER BY count DESC
                LIMIT 10
            """)
            format_metrics = cursor.fetchall()

            cursor.execute("""
                SELECT MIN(publish_year) as earliest_year,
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
        traceback.print_exc()
        return handle_error(e)


if __name__ == '__main__':
    print("Server running on http://localhost:5001")
    app.run(debug=True, port=5001)
