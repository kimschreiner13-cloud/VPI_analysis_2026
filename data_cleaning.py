import pandas as pd

#Read raw data
df = pd.read_csv(
    "data/vpi_raw.csv",
    sep=";",
    header=[7, 8],
    encoding="utf-8"
)

#Check if the raw data was read correctly
print("Original shape:", df.shape)
print(df.head())

#-----------------------------
#1. Simplify the column names
#-----------------------------
new_columns = []

for column in df.columns:
    if column[0].startswith("Unnamed"):
        new_columns.append(column[1]) #Stay with the name as there is no year or month
    else:
        new_columns.append(column[0] + "-" + column[1]) #Connect year and month for the other columns

df.columns = new_columns

#year-month and not a tuple anymore (year, month)

#--------------------------------
#2. Rename the first two columns
#--------------------------------
df = df.rename(columns={
    "Unnamed: 0_level_1": "Kategoriecode",
    "Unnamed: 1_level_1": "Kategorie"
})

#----------------------------------------
#3. Convert wide format into long format
#----------------------------------------
df_long = df.melt(
    id_vars=["Kategoriecode", "Kategorie"], #columns that stay
    var_name="Monat", #all month columns are now aggregated to one new column
    value_name="VPI" #all values are now aggregated to one new column
)
