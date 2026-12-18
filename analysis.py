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

#Sort data by category and month
main_categories_all = main_categories.sort_values(
    ["Kategoriecode", "Monat"]
)


#========================================================================================================================================
#Research Question 1: How have consumer prices developed across the twelve main consumption categories in Germany between 2016 and 2026?
#========================================================================================================================================
#---------------------------------------------------
#1. Calculation of the monthly inflation rate (YoY)
#---------------------------------------------------
main_categories_all["Inflationsrate_YoY"] = (
    main_categories_all.groupby("Kategoriecode")["VPI"] #groupby ensures that pandas performs the calculation separately for each category
    .pct_change(periods=12, fill_method=None) * 100 #compares each month to the same month of the previous year, pct_change() calculates the relative percentage change, *100 converts the result in percentage
)
#-->the values show us how much the prices have risen compared with the same month of the previous year
#-->Inflation rate for each individual month: comparing the price development over time

#Filter data for the period 2016-2026
main_categories = main_categories_all[
    main_categories_all["Monat"].dt.year.between(2016, 2026)
].copy()

#On 18.12.2026 the values for December 2026 were missing, therfore I will wait until January 2027 and calculate it again
print("\nMissing inflation rates by year:")
print(
    main_categories.groupby(main_categories["Monat"].dt.year)[
        "Inflationsrate_YoY"
    ].apply(lambda x: x.isna().sum())
)

print("\nMissing VPI values in 2026:")
print(
    main_categories[
        main_categories["Monat"].dt.year == 2026
    ].groupby("Monat")["VPI"].apply(lambda x: x.isna().sum())
)

#----------------------------------------------------
#2. Calculation of the average annual inflation rate
#----------------------------------------------------
yearly_inflation = (
    main_categories
    .groupby([
        main_categories["Monat"].dt.year,
        "Kategorie"
    ])["Inflationsrate_YoY"]
    .mean() #add the twelve monthly inflation rates and divide by twelve
    .reset_index()
)
#-->average annual inflation rate by category: comparing years

#Rename year column
yearly_inflation = yearly_inflation.rename(
    columns={"Monat": "Jahr"}
)

# Display results
print("\nAverage yearly inflation rates:")
print(yearly_inflation.head(20))

print("\nMonthly inflation rates:")
print(
    main_categories[
        ["Kategorie", "Monat", "VPI", "Inflationsrate_YoY"]
    ].head(20)
)

# df: Complete cleaned dataset containing all 441 categories
# main_categories_all: The 12 main consumption categories with data from 1991 onwards and calculated YoY inflation rates
# main_categories: The 12 main consumption categories from 2016 to 2026 with monthly YoY inflation rates
# yearly_inflation: Average annual YoY inflation rates for each category