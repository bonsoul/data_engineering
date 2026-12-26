FROM apache/airflow:3.4.1
RUN pip install "apache-airflow==${AIRFLOW_VERSION}" pandas sqlalchemy psycopg2-binary
COPY scripts/ /opt/airflow/dags/
