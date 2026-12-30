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


# edit 1: monthly schedule
@dag(schedule="0 6 15 * *", catchup=False, params={"month": Param("", type="string")})
def load_taxi():
    @task
    def load(params: dict, dag_run):
        # edit 2: pick the month automatically if none is typed
        month = params["month"]
        if not month:
            d = dag_run.run_after
            y, m = divmod(d.year * 12 + d.month - 1 - 3, 12)
            month = f"{y}-{m + 1:02d}"

        with tempfile.NamedTemporaryFile(suffix=".parquet") as f:
            urlretrieve(URL.format(month), f.name)
            with psycopg.connect(DB) as conn, conn.cursor() as cur:
                cur.execute(
                    "ALTER TABLE yellow_trips ADD COLUMN IF NOT EXISTS source_month text"
                )
                # edit 3: column found in files from 2025
                cur.execute(
                    "ALTER TABLE yellow_trips ADD COLUMN IF NOT EXISTS cbd_congestion_fee double precision"
                )
                # rows from your first load are January
                cur.execute(
                    "UPDATE yellow_trips SET source_month = '2024-01' WHERE source_month IS NULL"
                )
                # makes reruns safe
                cur.execute(
                    "DELETE FROM yellow_trips WHERE source_month = %s", (month,)
                )
                for batch in pq.ParquetFile(f.name).iter_batches(batch_size=100_000):
                    table = pa.Table.from_batches([batch]).append_column(
                        "source_month", pa.array([month] * batch.num_rows)
                    )
                    buf = io.BytesIO()
                    pacsv.write_csv(table, buf)
                    cols = ", ".join(f'"{c}"' for c in table.column_names)
                    with cur.copy(
                        f"COPY yellow_trips ({cols}) FROM STDIN (FORMAT csv, HEADER true)"
                    ) as copy:
                        copy.write(buf.getvalue())
        return month

    @task
    def check(month: str):
        sql = """
            SELECT COUNT(*),
                   COUNT(*) FILTER (WHERE total_amount < 0
                       OR trip_distance <= 0
                       OR tpep_dropoff_datetime <= tpep_pickup_datetime
                       OR to_char(tpep_pickup_datetime, 'YYYY-MM') <> %s)
            FROM yellow_trips
            WHERE source_month = %s
        """
        with psycopg.connect(DB) as conn:
            total, bad = conn.execute(sql, (month, month)).fetchone()

        if total == 0:
            raise ValueError(f"No rows loaded for {month}")

        share = bad / total
        print(f"{month}: {total} rows, {bad} bad ({share:.2%})")
        if share > 0.10:
            raise ValueError(f"Too many bad rows: {share:.2%}")

    check(load())


load_taxi()
