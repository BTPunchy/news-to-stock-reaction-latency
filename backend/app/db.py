import os
import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

SNAPSHOT_ARTICLES = """
    WITH predictions AS (
        SELECT 'A' AS name, article_id, ground_truth_soa, predicted_soa FROM public.predictions_a
        UNION ALL
        SELECT 'B', article_id, ground_truth_soa, predicted_soa FROM public.predictions_b
        UNION ALL
        SELECT 'C', article_id, ground_truth_soa, predicted_soa FROM public.predictions_c
        UNION ALL
        SELECT 'D', article_id, ground_truth_soa, predicted_soa FROM public.predictions_d
    ),
    page AS (
        SELECT n.id, n.headline, n.summary, n.source, n.url, n.symbols,
               n.created_at AS published_at
        FROM public.news n
        JOIN (SELECT DISTINCT article_id FROM predictions) p ON p.article_id = n.id
        WHERE strpos(lower(n.headline), lower(%s)) > 0
        ORDER BY n.created_at DESC NULLS LAST, n.id DESC
        LIMIT %s OFFSET %s
    )
    SELECT page.id::text AS article_id, page.headline, page.summary, page.source,
           page.url, page.symbols, page.published_at,
           (s.positive_score - s.negative_score)::double precision AS sentiment_score,
           w.weight_pct AS news_weight,
           'Weight audit total (%%)' AS news_weight_label,
           e.experiments
    FROM page
    LEFT JOIN public.ensemble_finsense_distilroberta s ON s.article_id = page.id
    LEFT JOIN LATERAL (
        SELECT sum(weight_pct)::double precision AS weight_pct
        FROM public.weight_audit
        WHERE article_id = page.id
        HAVING count(DISTINCT build_id) = 1
    ) w ON true
    CROSS JOIN LATERAL (
        SELECT jsonb_object_agg(name, jsonb_build_object(
            'observed_soa', ground_truth_soa, 'predicted_soa', predicted_soa
        )) AS experiments
        FROM predictions WHERE article_id = page.id
    ) e
    ORDER BY page.published_at DESC NULLS LAST, page.id DESC
"""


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
            cursor.execute("""
                SELECT to_regclass('v2.dataset_builds') IS NULL AS use_snapshot
            """)
            use_snapshot = cursor.fetchone()["use_snapshot"]
            cursor.execute(SNAPSHOT_ARTICLES if use_snapshot else query, (search, limit, offset))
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