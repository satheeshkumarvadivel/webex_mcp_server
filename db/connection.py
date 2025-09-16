"""Database connection module for the Webex MCP Server."""
import os
import psycopg2
from psycopg2.extras import RealDictCursor
from contextlib import contextmanager
from typing import Generator, Dict, Any
from dotenv import load_dotenv

# Ensure environment variables are loaded
load_dotenv()

def get_db_config() -> Dict[str, str]:
    """Get database configuration from environment variables.
    
    Returns:
        Dict containing database connection parameters.
    """
    return {
        'dbname': os.getenv('POSTGRES_DB', 'webex_agent'),
        'user': os.getenv('POSTGRES_USER', 'postgres'),
        'password': os.getenv('POSTGRES_PASSWORD', 'postgres'),
        'host': os.getenv('POSTGRES_HOST', 'host.docker.internal'),
        'port': os.getenv('POSTGRES_PORT', '50074')
    }

@contextmanager
def get_db_connection() -> Generator[psycopg2.extensions.connection, None, None]:
    """Get a database connection.
    
    Yields:
        A PostgreSQL database connection.
    """
    config = get_db_config()
    conn = None
    try:
        conn = psycopg2.connect(**config)
        yield conn
    finally:
        if conn is not None:
            conn.close()

@contextmanager
def get_db_cursor() -> Generator[psycopg2.extensions.cursor, None, None]:
    """Get a database cursor.
    
    Yields:
        A PostgreSQL database cursor that returns results as dictionaries.
    """
    with get_db_connection() as conn:
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        try:
            yield cursor
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()
