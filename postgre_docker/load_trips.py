# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas", "pyarrow", "sqlalchemy", "psycopg[binary]"]
# ///
import os

import pyarrow.parquet as pq
from sqlalchemy import create_engine, inspect, text

engine = create_engine(os.environ["DATABASE_URL"])

with engine.begin() as conn:  # all or nothing
    if inspect(conn).has_table("yellow_trips"):
        conn.execute(text("TRUNCATE TABLE yellow_trips"))
    for batch in pq.ParquetFile("trips.parquet").iter_batches(batch_size=100_000):
        batch.to_pandas().to_sql("yellow_trips", conn, if_exists="append", index=False)
        print(f"Loaded {batch.num_rows} rows")