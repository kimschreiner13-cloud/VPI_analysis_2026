import pandas as pd

#Load cleaned dataset
df = pd.read_csv(
    "data/vpi_clean.csv",
    sep=";",
    decimal=",",
    parse_dates=["Monat"],
    encoding="utf-8"
)

#-------------------------------------------------
#1. Filter for the 12 main consumption categories
#-------------------------------------------------
main_categories = df[
    df["Kategoriecode"].str.len()==7 #main code is 7 digits long
].copy() #.copy() to create an independent/shallow copy of the data allowing o modify the new outer container without accidentally altering the original data

#Check the number of categories
print("Number of main categories:")
print(main_categories["Kategoriecode"].nunique()) #12 is correct

#Display the categories
print("Main categories:")
print(
    main_categories[["Kategoriecode", "Kategorie"]]
    .drop_duplicates()
    .sort_values("Kategoriecode")
)

#------------------------------------
#2. Filter for time period 2016-2026
#------------------------------------
main_categories = main_categories[(main_categories["Monat"].dt.year >= 2016)&
                                  (main_categories["Monat"].dt.year <= 2026)
                                  ].copy()

print("Filtered dataset shape:")
print(main_categories.shape) #(1584,5)



