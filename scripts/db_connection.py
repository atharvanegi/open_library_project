import psycopg2
import psycopg2.extras
from contextlib import contextmanager

DB_CONFIG = {
    'dbname': 'openlibrary',
    'user': 'atharvanegi',
    'host': 'localhost'
}

def get_connection():
    """Get database connection"""
    return psycopg2.connect(**DB_CONFIG)

@contextmanager
def get_cursor(cursor_factory=psycopg2.extras.RealDictCursor):
    """
    Context manager for database cursor
    Usage:
        with get_cursor() as cursor:
            cursor.execute("SELECT * FROM edition")
            results = cursor.fetchall()
    """
    conn = get_connection()
    cursor = conn.cursor(cursor_factory=cursor_factory)
    try:
        yield cursor
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        cursor.close()
        conn.close()

# Test connection
if __name__ == '__main__':
    try:
        with get_cursor() as cursor:
            cursor.execute("SELECT COUNT(*) FROM edition")
            count = cursor.fetchone()
            print(f"✅ Database connection successful!")
            print(f"   Total editions: {count['count']}")
    except Exception as e:
        print(f"❌ Database connection failed: {e}")