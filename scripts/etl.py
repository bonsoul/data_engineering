import os
from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.types import Date

CSV = Path(os.getenv("HEPB_CSV", r"C:\Users\ADMIN\Documents\data_engineering\Hep B Data\Hep_B_Combined.csv"))
OUT = CSV.parent / "staging"
URL = os.getenv("WAREHOUSE_URL", "postgresql+psycopg2://postgres:dw@localhost:5433/warehouse")

CORE = {
 "household": {"rdt_result": "household__Screening (DiaSpot HBsAg RDT)",
   "sex": "household__N2Sex1", "age": "household__N1Ageinyears1",
   "county": "household__N5County", "sub_county": "household__N6SubCounty",
   "ward": "household__N7Ward", "interview_date": "household__Dateofinterview"},
 "prison": {"rdt_result": "prison__Field screening diaspot (HBsAg) RDT",
   "age": "prison__Age", "county": "prison__HomeCounty",  # home, not prison location
   "sub_county": "prison__SubCounty", "ward": "prison__Ward",
   "interview_date": "prison__DateofInterview"},
 "hcw": {"rdt_result": "hcw__Screening (Diaspot HBsAg) RDT",
   "sex": "hcw__Q07Sex", "age": "hcw__Q08Ageinyears", "county": "hcw__County",
   "sub_county": "hcw__Q01SubCounty", "ward": "hcw__Ward",
   "interview_date": "hcw__Interviewdate"},
}

# identifying fields kept out of the warehouse
PII = ["household__N2QuestinnaireNo", "household__Nameofinterviewer",
       "household__N8Village", "household__Latitude", "household__Longitude",
       "prison__QuestionnaireNumber", "prison__BlockName", "prison__DatefoBirth",
       "prison__HomeResidence", "hcw__Q00Uniquecode", "hcw__Q03Facilityname",
       "hcw__Q04MFLcode"]

def extract():
    OUT.mkdir(exist_ok=True)
    df = pd.read_csv(CSV, low_memory=False)
    assert df["record_key"].is_unique, "duplicate record_key"
    path = OUT / "raw.csv"
    df.to_csv(path, index=False)
    return str(path)

def transform(path):
    df = pd.read_csv(path, low_memory=False)
    parts = []
    for cohort, cols in CORE.items():
        rows = df[df.filter(like=f"{cohort}__").notna().any(axis=1)]
        part = pd.DataFrame({"record_key": rows["record_key"], "cohort": cohort})
        for new, old in cols.items():
            part[new] = rows[old]
        parts.append(part)
    people = pd.concat(parts, ignore_index=True)

    for col in ["rdt_result", "sex", "county", "sub_county", "ward"]:
        people[col] = people[col].str.strip().str.title()
    people["age"] = pd.to_numeric(people["age"], errors="coerce")

    # two date formats: year-month-day and day/month/year
    raw = people["interview_date"].astype("string").str.strip()
    iso = pd.to_datetime(raw, format="%Y-%m-%d", errors="coerce")
    dmy = pd.to_datetime(raw, format="%d/%m/%Y", errors="coerce")
    people["interview_date"] = iso.fillna(dmy)
    print("Unparsed dates:", raw[raw.notna() & people["interview_date"].isna()].unique())

    skip = PII + ["source_cohort"] + [c for m in CORE.values() for c in m.values()]
    answers = (df.drop(columns=skip)
                 .melt(id_vars="record_key", var_name="question", value_name="answer")
                 .dropna(subset=["answer"]))
    answers["answer"] = answers["answer"].astype(str).str.strip()

    print(people["cohort"].value_counts())
    print(people["rdt_result"].value_counts(dropna=False))

    p, a = OUT / "dim_participant.csv", OUT / "fact_response.csv"
    people.to_csv(p, index=False)
    answers.to_csv(a, index=False)
    return [str(p), str(a)]

def load(paths):
    with create_engine(URL).begin() as con:
        for path in paths:
            df = pd.read_csv(path)
            if "interview_date" in df:
                df["interview_date"] = pd.to_datetime(df["interview_date"])
            df.to_sql(Path(path).stem, con, if_exists="replace",
                      index=False, dtype={"interview_date": Date()})

if __name__ == "__main__":
    load(transform(extract()))