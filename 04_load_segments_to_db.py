"""Optional: loads customer_segments.csv into sales.duckdb so Metabase can query it.
Stop Metabase first, run this, restart Metabase, then click
'Sync database schema' in Admin settings -> Databases -> Sales."""
import duckdb

con = duckdb.connect("sales.duckdb")
con.execute("""
CREATE OR REPLACE TABLE customer_segments AS
SELECT * FROM read_csv_auto('customer_segments.csv')
""")
print(con.execute("SELECT segment, COUNT(*) AS customers FROM customer_segments GROUP BY segment ORDER BY segment").fetchall())
con.close()
