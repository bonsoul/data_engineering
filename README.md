# Data Engineering Practice

A collection of data analysis, SQL, SQLite, PostgreSQL, and weather data pipeline exercises.

## Repository Structure

```text
data/          CSV and Excel datasets
databases/     Local SQLite database files
notebooks/     Jupyter notebooks
scripts/       Python data and weather pipeline scripts
sql/           SQLite and PostgreSQL query examples
assets/        Supporting assessment documents
```

## Topics

- Python and pandas data analysis
- Data cleaning and exploratory analysis
- SQL queries and database concepts
- SQLite and PostgreSQL workflows
- Direct marketing campaign analysis
- OpenWeatherMap API data pipelines

## Setup

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Copy `.env.example` to `.env` and add credentials for PostgreSQL and OpenWeatherMap.

## Run the Weather Pipelines

```powershell
# SQLite
python scripts/weather_db.py
python scripts/weather_db.py --query

# PostgreSQL
python scripts/weather_pg.py --migrate
python scripts/weather_pg.py --query
```
