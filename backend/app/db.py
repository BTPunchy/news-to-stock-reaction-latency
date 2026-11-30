import os
import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")


def list_articles(search, offset, limit):
    query = """
        WITH latest_build AS (
            SELECT build_id FROM v2.dataset_builds
            WHERE status = 'features_ready'
            ORDER BY completed_at DESC NULLS LAST, started_at DESC, build_id
            LIMIT 1
        )
        SELECT n.id::text AS article_id, n.headline, n.summary, n.source,
               n.url, n.symbols, n.created_at AS published_at,
               d.soa AS observed_soa, d.news_weight, p.sentiment_polarity AS sentiment_score
        FROM latest_build b
        JOIN v2.dataset_common_base d USING (build_id)
        JOIN public.news n ON n.id = d.article_id
        LEFT JOIN v2.dataset_probability_based p USING (build_id, article_id)
        WHERE strpos(lower(n.headline), lower(%s)) > 0
        ORDER BY n.created_at DESC NULLS LAST, n.id DESC
        LIMIT %s OFFSET %s
    """
    conn = psycopg2.connect(DATABASE_URL, connect_timeout=5)
    try:
        conn.set_session(readonly=True)
        with conn, conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(query, (search, limit, offset))
            return cursor.fetchall()
    finally:
        conn.close()

def test_connection():
    try:
        conn = psycopg2.connect(DATABASE_URL)
        conn.close()
        return True
    except Exception as e:
        print(f"Database connection failed: {e}")
        return False