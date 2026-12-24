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

#Dropping the 4 rows without category names (Insight from 5. Missing values and cleaning)
df = df.dropna(subset=["Kategorie"])

#-------------------------------------------------
#3. Translate the 12 main categories into English
#-------------------------------------------------
category_mapping = {
    "CC13-01": "Food and non-alcoholic beverages",
    "CC13-02": "Alcoholic beverages and tobacco",
    "CC13-03": "Clothing and footwear",
    "CC13-04": "Housing, water, electricity, gas and other fuels",
    "CC13-05": "Furniture, furnishings and household equipment",
    "CC13-06": "Health",
    "CC13-07": "Transport",
    "CC13-08": "Communication",
    "CC13-09": "Recreation and culture",
    "CC13-10": "Education",
    "CC13-11": "Restaurants and hotels",
    "CC13-12": "Miscellaneous goods and services"
}

#Translate only the 12 main categories
df.loc[
    df["Kategoriecode"].isin(category_mapping.keys()),
    "Kategorie"
] = df["Kategoriecode"].map(category_mapping)

#Check translated main categories
main_categories = df[
    df["Kategoriecode"].str.len() == 7
]

print("Number of main categories:",
      main_categories["Kategorie"].nunique())

print(
    main_categories[["Kategoriecode", "Kategorie"]]
    .drop_duplicates()
    .sort_values("Kategoriecode")
)

#----------------------------------------
#4. Convert wide format into long format
#----------------------------------------
df_long = df.melt(
    id_vars=["Kategoriecode", "Kategorie"], #columns that stay
    var_name="Monat", #all month columns are now aggregated to one new column
    value_name="VPI" #all values are now aggregated to one new column
)

#--------------------------------------------------
#5. Convert month column from string into datetime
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

#-------------------------------
#6. Missing values and cleaning
#-------------------------------
#Show all rows with dots -> missing values
dots = df_long[df_long["VPI"] == "."]
print(dots.head(20))
print("Number of dots:", (df_long["VPI"] == ".").sum()) #79366 dots = missing values (before cleaning)

#Number of dots for each year
df_long["Jahr"]=df_long["Monat"].dt.year #extracts year from the date
dots = df_long[df_long["VPI"]=="."] #filter for all rows with "."
dots_per_year = dots.groupby("Jahr").size() #counts all dots ine each year 
print("Number of dots per year:")
print(dots_per_year) #1991-2014 -> 3300 dots, 2015-2019 -> 0 dots, 2020-2025 -> 24 dots, 2026 -> 22 dots


#Why do some years have dots (missing values)? Is there a pattern?

#Categories with the most dots (missing values)
dots_per_category = (
    dots.groupby(["Kategoriecode", "Kategorie"])
    .size()
    .sort_values(ascending=False)
)
#Length: 275 -> 275 different combinations of categories where at least one dot is
print("Categories with the most dots:")
print(dots_per_category)

#Number of all different category codes
print("Number of different category codes:", 
      df_long["Kategoriecode"].nunique()) #445
#Number of all different category names
print("Number of different category names:",
      df_long["Kategorie"].nunique()) #441

#Why is the number of all category codes not equal to the number of all category names? 445 != 441

name_per_code = (
    df_long[["Kategoriecode", "Kategorie"]]
    .drop_duplicates()
    .groupby("Kategoriecode")
    .size()
)
print(name_per_code[name_per_code > 1]) #Series([], dtype: int64) -> no category code has multiple names

codes_per_name = (
    df_long[["Kategoriecode", "Kategorie"]]
    .drop_duplicates()
    .groupby("Kategorie")
    .size()
)
print(codes_per_name[codes_per_name > 1]) #Series([], dtype: int64) -> no category name has multiple category codes

#-->Maybe there are empty category names because nunique() doesn't count NaN or NA

#Number of missing categroy codes
print("Missing category codes:",
      df_long["Kategoriecode"].isna().sum()) #0
#Number of missing category names
print("Missing category names:",
      df_long["Kategorie"].isna().sum()) #1728 -> In 1728 rows are missing category names

#Which category codes are behind the missing category names?

rows_without_names = df_long[
    df_long["Kategorie"].isna()
]
print(
    rows_without_names[
        ["Kategoriecode", "Kategorie", "Monat", "VPI"]
    ].head(20)
)
#  __________       NaN 1991-06-01  NaN
#2667  Dezember 2024: \r\nAufgrund des Umstiegs auf d...       NaN 1991-06-01  NaN
#2668         © Statistisches Bundesamt (Destatis), 2026       NaN 1991-06-01  NaN
#2669                       Stand: 17.12.2026 / 10:48:56       NaN 1991-06-01  NaN
#--> These 4 rows were incorrectly interpreted as data rows
# Dropping the 4 rows in "2. Rename the first two columns"

#Replace "." with missing values NA
df_long["VPI"] = df_long["VPI"].replace(".",pd.NA)

#Are there also some missing values in the 12 main categories?

#Select the 12 main categories
main_categories = df_long[
    df_long["Kategoriecode"].str.len() == 7
].copy()

#Count missing VPI values per main category
missing_main_categories = (
    main_categories.groupby(["Kategoriecode", "Kategorie"])["VPI"]
    .apply(lambda x: x.isna().sum())
    .sort_values(ascending=False)
)

print("\nMissing VPI values in the 12 main categories:")
print(missing_main_categories) #0 missing values in the main categories --> no further restrictions on my data analysis

#-------------------------------------------
#7. Convert VPI column from string to float
#-------------------------------------------
#Convert decimal comma into decimal point
df_long["VPI"] = df_long["VPI"].str.replace(",",".", regex=False) 
#regex=False tells string-matching method to treat pattern as a literal string instead of a regular expression

#Convert VPI column into numeric values
df_long["VPI"] = pd.to_numeric(df_long["VPI"], errors="coerce")
#if converting is not possible -> convert to NaN

print("\n--- DATA QUALITY CHECK ---")

print("DataFrame shape:", df_long.shape) #(190512,5)

print("\nData types:")
print(df_long.dtypes) #Kategoriecode: str, Kategorie: str, Monat: datetime64[us], VPI:float64, Jahr: int32

print("\nNumber of different category codes:",
      df_long["Kategoriecode"].nunique()) #441

print("\nNumber of different category names:",
      df_long["Kategorie"].nunique()) #441

print("\nMissing category names:",
      df_long["Kategorie"].isna().sum()) #0

print("\nMissing VPI values:",
      df_long["VPI"].isna().sum()) #84127 missing values (after cleaning) --> 44,2% of all observations (190512)

#---------------------------------
#8. Examining the COICOP-hierarchy
#---------------------------------
#Create a table with all unique categories
categories = (
    df_long[["Kategoriecode", "Kategorie"]]
    .drop_duplicates()
    .sort_values("Kategoriecode")
)

#Count the length of each category code
categories["Code_Length"] = (
    categories["Kategoriecode"].str.len()
)

print("\nNumber of categories per code length:")
print(categories.groupby("Code_Length").size()) #7:12, 8:44, 9:110, 10:275 --> Control calculation: 12+44+110+275 = 441
#--> the fixed prefix e.g. CC13- conists of 5 characters, therefore e.g. 7 means 5 + 2 of the hierarchy, dataset has 4 different levels of detail

#------------------------------
#9. Saving the cleaned dataset
#------------------------------
#Translate columns into English
df_long = df_long.rename(columns={
    "Kategoriecode": "Category_Code",
    "Kategorie": "Category",
    "Monat": "Month",
    "VPI": "CPI",
    "Jahr": "Year"
})

df_long.to_csv(
    "data/vpi_clean.csv",
    index=False,
    sep=";",
    decimal=",",
    encoding="utf-8"
)

#Control whether the time period is correct
print("First month:", df_long["Month"].min())
print("Last month:", df_long["Month"].max())
print("Number of months:", df_long["Month"].nunique())
