# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas", "pyarrow", "sqlalchemy", "psycopg[binary]"]
# ///
import pyarrow.parquet as pq
from sqlalchemy import create_engine

engine = create_engine("postgresql+psycopg://myuser:mypassword@127.0.0.1:5433/mydb")

mode = "replace"
for batch in pq.ParquetFile("trips.parquet").iter_batches(batch_size=100_000):
    batch.to_pandas().to_sql("yellow_trips", engine, if_exists=mode, index=False)
    mode = "append"
    print(f"Loaded {batch.num_rows} rows")