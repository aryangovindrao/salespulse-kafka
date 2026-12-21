"""PostgreSQL connection settings come from the Compose network."""
import os
import psycopg


def connect():
    return psycopg.connect(
        host=os.environ["PGHOST"], port=int(os.environ["PGPORT"]),
        dbname=os.environ["PGDATABASE"], user=os.environ["PGUSER"],
        password=os.environ["PGPASSWORD"], connect_timeout=5, autocommit=True,
    )


INSERT = """
    INSERT INTO sales (order_id, city, product, quantity, unit_price_inr, total_inr)
    VALUES (%s, %s, %s, %s, %s, %s)
    ON CONFLICT (order_id) DO NOTHING
"""


def save(db, order):
    # With autocommit on, a successful INSERT is committed before we return.
    values = (order.order_id, order.city, order.product, order.quantity,
              order.unit_price_inr, order.total)
    return db.execute(INSERT, values).rowcount == 1


SUMMARY = "SELECT COUNT(*), COALESCE(SUM(total_inr), 0) FROM sales"
BY_CITY = """
    SELECT city, SUM(total_inr) AS revenue_inr
    FROM sales GROUP BY city ORDER BY revenue_inr DESC, city
"""
RECENT = """
    SELECT order_id, city, product, quantity, total_inr FROM sales
    ORDER BY sequence_id DESC LIMIT 10
"""
