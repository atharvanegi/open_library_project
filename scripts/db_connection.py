import psycopg2
import psycopg2.extras
from psycopg2 import pool
from contextlib import contextmanager

DB_CONFIG = {
    'dbname': 'openlibrary',
    'user': 'atharvanegi',
    'host': 'localhost'
}

connection_pool = None

def get_pool():
    global connection_pool
    if connection_pool is None:
        connection_pool = pool.SimpleConnectionPool(
            minconn=1,
            maxconn=20,
            **DB_CONFIG
        )
    return connection_pool

def get_connection():
    return psycopg2.connect(**DB_CONFIG)

@contextmanager
def get_cursor(cursor_factory=psycopg2.extras.RealDictCursor):
    pool_obj = get_pool()
    conn = pool_obj.getconn()
    cursor = conn.cursor(cursor_factory=cursor_factory)
    try:
        yield cursor
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        cursor.close()
        pool_obj.putconn(conn)

if __name__ == '__main__':
    try:
        with get_cursor() as cursor:
            cursor.execute("SELECT COUNT(*) as count FROM edition")
            count = cursor.fetchone()
            print(f"Database connected: {count['count']:,} editions")
    except Exception as e:
        print(f"Connection failed: {e}")