import pandas as pd

path = r"C:\Users\ADMIN\Documents\data_engineering\Hep B Data\Hep_B_Combined.csv"
df = pd.read_csv(path, low_memory=False)

print("Rows, columns:", df.shape)
print("Duplicate rows:", df.duplicated().sum())
print(pd.DataFrame({
    "type": df.dtypes.astype(str),
    "missing": df.isna().sum(),
    "unique": df.nunique(),
}).to_string())