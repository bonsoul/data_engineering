import io
import tempfile
from urllib.request import urlretrieve

import psycopg
import pyarrow as pa
import pyarrow.csv as pacsv
import pyarrow.parquet as pq
from airflow.sdk import Param, dag, task

URL = "https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_{}.parquet"
DB = "host=db port=5432 dbname=mydb user=myuser password=mypassword"


@dag(schedule=None, catchup=False, params={"month": Param("2024-02", type="string")})
def load_taxi():
    @task
    def load(params: dict):
        month = params["month"]
        with tempfile.NamedTemporaryFile(suffix=".parquet") as f:
            urlretrieve(URL.format(month), f.name)
            with psycopg.connect(DB) as conn, conn.cursor() as cur:
                cur.execute("ALTER TABLE yellow_trips ADD COLUMN IF NOT EXISTS source_month text")
                # rows from your first load are January
                cur.execute("UPDATE yellow_trips SET source_month = '2024-01' WHERE source_month IS NULL")
                # makes reruns safe
                cur.execute("DELETE FROM yellow_trips WHERE source_month = %s", (month,))
                for batch in pq.ParquetFile(f.name).iter_batches(batch_size=100_000):
                    table = pa.Table.from_batches([batch]).append_column(
                        "source_month", pa.array([month] * batch.num_rows))
                    buf = io.BytesIO()
                    pacsv.write_csv(table, buf)
                    cols = ", ".join(f'"{c}"' for c in table.column_names)
                    with cur.copy(f"COPY yellow_trips ({cols}) FROM STDIN (FORMAT csv, HEADER true)") as copy:
                        copy.write(buf.getvalue())

    load()


load_taxi()