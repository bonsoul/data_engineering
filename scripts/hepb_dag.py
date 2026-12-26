from airflow.sdk import dag, task
import etl

@dag(schedule=None, catchup=False)
def hepb_pipeline():
    task(etl.load)(task(etl.transform)(task(etl.extract)()))

hepb_pipeline()
