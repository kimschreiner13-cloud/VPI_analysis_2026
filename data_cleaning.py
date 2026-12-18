import pandas as pd

#Read raw data
df = pd.read_csv(
    "data/vpi_raw.csv",
    sep=";",
    header=[7, 8],
    encoding="utf-8"
)

#Check if the raw data was read correctly
print("Original shape:", df.shape) #(445 rows,434 columns)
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

#originally the table has two time series (year and month)
#now year-month and not a tuple anymore (year, month) as a better basis for calculations later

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

#--------------------------------------------------
#4. Convert month column from string into datetime
#--------------------------------------------------
month_mapping = {
    "Januar":"01",
    "Februar":"02",
    "März": "03",
    "April": "04",
    "Mai": "05",
    "Juni": "06",
    "Juli": "07",
    "August": "08",
    "September": "09",
    "Oktober": "10",
    "November": "11",
    "Dezember": "12"
}

#applies the function created with lambda to each individual value in the column "Monat"
#each string in the month column is divided in year and month, the month is mapped to the number in the dictionary, always the first of each month is appended
df_long["Monat"] = df_long["Monat"].apply(
    lambda x: x.split("-")[0]+"-"+month_mapping[x.split("-")[1]]+"-01"
)

#From data type string to datetime
df_long["Monat"] = pd.to_datetime(df_long["Monat"])

print("date column:")
print(df_long[["Monat", "VPI"]].head())
print(df_long.dtypes) #Monat datetime64[us]
