import pandas as pd

#Load cleaned dataset
df = pd.read_csv(
    "data/vpi_clean.csv",
    sep=";",
    decimal=",",
    parse_dates=["Month"],
    encoding="utf-8"
)

#-------------------------------------------------
#1. Filter for the 12 main consumption categories
#-------------------------------------------------
main_categories = df[
    df["Category_Code"].str.len()==7 #main code is 7 digits long
].copy() #.copy() to create an independent/shallow copy of the data allowing to modify the new outer container without accidentally altering the original data

#Sort data by category and month to ensure that the order in which I compare the categories is correct
main_categories_all = main_categories.sort_values(
    ["Category_Code", "Month"]
)

#========================================================================================================================================
#Research Question 1: How have consumer prices developed across the twelve main consumption categories in Germany between 2016 and 2026?
#========================================================================================================================================
#---------------------------------------------------
#1. Calculation of the monthly inflation rate (YoY)
#---------------------------------------------------
main_categories_all["Inflationsrate_YoY"] = (
    main_categories_all.groupby("Category_Code")["CPI"] #groupby ensures that pandas performs the calculation separately for each category
    .pct_change(periods=12, fill_method=None) * 100 #compares each month to the same month of the previous year, pct_change() calculates the relative percentage change, *100 converts the result in percentage
)
#-->the values show us how much the prices have risen compared with the same month of the previous year
#-->Inflation rate for each individual month: comparing the price development over time

#Filter data for the period 2016-2026
main_categories = main_categories_all[
    main_categories_all["Month"].dt.year.between(2016, 2026)
].copy()

'''
#On 18.12.2026 the values for December 2026 were missing, therfore I will wait until January 2027 and calculate it again
print("Missing inflation rates by year:")
print(
    main_categories.groupby(main_categories["Month"].dt.year)[
        "Inflationsrate_YoY"
    ].apply(lambda x: x.isna().sum())
)

print("Missing VPI values in 2026:")
print(
    main_categories[
        main_categories["Month"].dt.year == 2026
    ].groupby("Month")["CPI"].apply(lambda x: x.isna().sum())
)
'''
#----------------------------------------------------
#2. Calculation of the average annual inflation rate
#----------------------------------------------------
yearly_inflation = (
    main_categories
    .groupby([
        main_categories["Month"].dt.year,
        "Category"
    ])["Inflationsrate_YoY"]
    .mean() #calculates the average of the available monthly YoY inflation rates (add the twelve monthly inflation rates and divide by twelve)
    .reset_index()
)
#-->average annual inflation rate by category: comparing years

#Rename year column
yearly_inflation = yearly_inflation.rename(
    columns={"Month": "Year"}
)

# Display results
print("\nAverage annual inflation rates:")
print(yearly_inflation.head(20))

print("\nMonthly inflation rates:")
print(
    main_categories[
        ["Category", "Month", "CPI", "Inflationsrate_YoY"]
    ].head(20)
)

# df: Complete cleaned dataset containing all 441 categories
# main_categories_all: The 12 main consumption categories with data from 1991 onwards and calculated YoY inflation rates
# main_categories: The 12 main consumption categories from 2016 to 2026 with monthly YoY inflation rates
# yearly_inflation: Average annual YoY inflation rates for each category

#==================================================================================================
#Research Question 2: Which consumption categories have experienced the strongest price increases?
#==================================================================================================
#------------------------------------------------------------------
#1. Identify the category with the highest inflation rate per year
#------------------------------------------------------------------
highest_inflation = yearly_inflation.loc[
    yearly_inflation.groupby("Year")["Inflationsrate_YoY"].idxmax() #group by year, idmax() fins the index with the highest value, .loc to select that row
]
print("Category with the highest average inflation rate per year:")
print(highest_inflation)
'''
     Jahr                                       Kategorie  Inflationsrate_YoY
0    2016            Alkoholische Getränke und Tabakwaren            2.248829
22   2017                                         Verkehr            2.891259
34   2018                                         Verkehr            3.195165
41   2019  Gaststätten- und Beherbergungsdienstleistungen            2.617395
49   2020               Andere Waren und Dienstleistungen            2.590408
70   2021                                         Verkehr            7.704311
80   2022        Nahrungsmittel und alkoholfreie Getränke           12.533633 #Start of the Ukraine war 24.February 2022
92   2023        Nahrungsmittel und alkoholfreie Getränke           12.545725
97   2024               Andere Waren und Dienstleistungen            6.382590
109  2025               Andere Waren und Dienstleistungen            5.658470
130  2026                                         Verkehr            6.687813 #Start of the Iran war 28.February 2026
'''
#Identify the top 3 categories with the highest inflation rate per year
top_3_inflation = (
    yearly_inflation
    .groupby("Year")
    .apply(
        lambda x: x.nlargest(3, "Inflationsrate_YoY"),
        include_groups=False
    )
    .reset_index(level=0)
)
print("Top 3 categories with the highest average inflation rate per year:")
print(top_3_inflation)
'''
For example:
     Jahr                                       Kategorie  Inflationsrate_YoY
80   2022        Nahrungsmittel und alkoholfreie Getränke           12.533633
82   2022                                         Verkehr           11.480553
79   2022   Möbel, Leuchten, Geräte u.a. Haushaltszubehör            7.587404
92   2023        Nahrungsmittel und alkoholfreie Getränke           12.545725
84   2023            Alkoholische Getränke und Tabakwaren            8.602103
89   2023  Gaststätten- und Beherbergungsdienstleistungen            8.185390
130  2026                                         Verkehr            6.687813
123  2026                                   Bildungswesen            4.465304
121  2026               Andere Waren und Dienstleistungen            4.221631
'''
#FURTHER INVESTIGATION: Which products belong to the category "Andere Waren und Dienstleistungen" as it is for example 2020 the ceatgory with the highest inflation rate?

#Display all subcategories
other_services = (
    df[df["Category_Code"].str.startswith("CC13-12")]
    [["Category_Code", "Category"]]
    .drop_duplicates()
    .sort_values("Category_Code")
)
print("Subcategories of 'Andere Waren und Dienstleistungen':")
print(other_services.to_string(index=False))
'''
For example:
Körperpflege, Friseurleistungen, Elektrische Geräte für die Körperpflege, Schmuck und Uhren, Versicherngsdienstleistungen für die Gesundheit
'''
#FURTHER INVENSTIGATION: 2020 was the begin of the Coronavirus pandemic. Could there be a connection to the category? Which subcategories had the highest inflation in 2020?

#Select the subcategories directly below the main category
other_services = df[
    (df["Category_Code"].str.startswith("CC13-12"))
    & (df["Category_Code"].str.len() == 8)
].copy()

#Calculate monthly year-over-year inflation rates
other_services = other_services.sort_values(
    ["Category_Code", "Month"]
)

other_services["Inflationsrate_YoY"] = (
    other_services.groupby("Category_Code")["CPI"]
    .pct_change(periods=12, fill_method=None) * 100
)

#Calculate average inflation rate in 2020
top_3_2020 = (
    other_services[other_services["Month"].dt.year == 2020]
    .groupby(["Category_Code", "Category"])["Inflationsrate_YoY"]
    .mean()
    .nlargest(3)
)

print("Top 3 subcategories with the highest inflation in 2020:")
print(top_3_2020)

'''Kategoriecode  Kategorie                              
CC13-124       Dienstleistungen sozialer Einrichtungen    5.536763
CC13-126       Finanzdienstleistungen, a.n.g.             4.540753
CC13-121       Körperpflege                               1.344029
'''
#------------------------------------------------------------------
#2. Identify the category with the highst inflation rate per month
#------------------------------------------------------------------
# Remove rows with missing YoY inflation rates (December 2026)
monthly_valid = main_categories.dropna(
    subset=["Inflationsrate_YoY"]
)

highest_inflation_monthly = monthly_valid.loc[
    monthly_valid.groupby("Month")["Inflationsrate_YoY"].idxmax() #group by month
]
print("Category with the highest inflation rate per month:")
print(highest_inflation_monthly[
    ["Month", "Category", "Inflationsrate_YoY"]
])

#-------------------------------------------------------------------------------
#3. For own interest: Identify category with the lowest inflation rate per year
#-------------------------------------------------------------------------------
lowest_inflation = yearly_inflation.loc[
    yearly_inflation.groupby("Year")["Inflationsrate_YoY"].idxmin() #group by year, idmax() fins the index with the highest value, .loc to select that row
]
print("Category with the lowest average inflation rate per year:")
print(lowest_inflation)
'''
     Jahr                                      Kategorie  Inflationsrate_YoY
9    2016                     Post und Telekommunikation           -1.235551
21   2017                     Post und Telekommunikation           -1.204203
33   2018                     Post und Telekommunikation           -1.049533
45   2019                     Post und Telekommunikation           -0.680309
58   2020                                        Verkehr           -2.289962
69   2021                     Post und Telekommunikation           -0.580928
81   2022                     Post und Telekommunikation            0.026739
93   2023                     Post und Telekommunikation            0.345521
105  2024                     Post und Telekommunikation           -0.673943
117  2025                     Post und Telekommunikation           -0.670776
127  2026  Möbel, Leuchten, Geräte u.a. Haushaltszubehör            0.069730
'''

#------------------------------------------------------------
#4. Calculate the total price increase between 2016 and 2026
#------------------------------------------------------------
#Which categories have seen the sharpest price increases over the entire period?

#Select January 2016 and November 2026
comparison_data = main_categories[
    main_categories["Month"].isin([ #.isin chooes only the two chosen months
        pd.Timestamp("2016-01-01"),
        pd.Timestamp("2026-11-01") 
])
].copy()

#Keep only the relevant columns
comparison_data = comparison_data[
    ["Category", "Month", "CPI"]
]

#Transform the data from long format into wide format
price_comparison = comparison_data.pivot( #every category is one row and every month has his own column
    index="Category",
    columns="Month",
    values="CPI"
)

#Calculate the percentage price increase
price_comparison["Preissteigerung_2016_2026"] = (
    (price_comparison[pd.Timestamp("2026-11-01")] /
     price_comparison[pd.Timestamp("2016-01-01")] - 1) * 100
)

#Sort categories by price increase
price_comparison = price_comparison.sort_values(
    "Preissteigerung_2016_2026",
    ascending=False #sort from highest to lowest value
)

print("Total price increase by category (January 2016 - November 2026):")
print(price_comparison[["Preissteigerung_2016_2026"]])

'''
Monat                                               Preissteigerung_2016_2026
Kategorie                                                                    
Gaststätten- und Beherbergungsdienstleistungen                      51.438053
Nahrungsmittel und alkoholfreie Getränke                            50.602410
Alkoholische Getränke und Tabakwaren                                47.767857
Verkehr                                                             45.192308
Andere Waren und Dienstleistungen                                   42.703863
Freizeit, Unterhaltung und Kultur                                   29.847495
Wohnung, Wasser, Strom, Gas und andere Brennstoffe                  28.860490
Bildungswesen                                                       28.832487
Gesundheit                                                          23.182297
Möbel, Leuchten, Geräte u.a. Haushaltszubehör                       20.777892
Bekleidung und Schuhe                                               18.201058
Post und Telekommunikation                                          -5.476865
'''

#-----------------------------------------------------------------
#5. Calculate the price increase for each year compared with 2016
#-----------------------------------------------------------------
#How has the price increase for each category changed over time?

#Select January values for all years from 2016 to 2026
january_data = main_categories[
    main_categories["Month"].dt.month == 1
].copy()

#Calculate price increase compared with January 2016
january_data["Preissteigerung_seit_2016"] = (
    january_data.groupby("Category_Code")["CPI"] #.groupby calculates every category separate
    .transform(lambda x: (x / x.iloc[0] - 1) * 100) #.iloc selects the first value of every category
)

print("Price increase compared with 2016:")
print(
    january_data[
        ["Year", "Category", "CPI", "Preissteigerung_seit_2016"]
    ]
)


#=============================================================================================
#Research Question 3: How does individual consumption behaviour influence personal inflation?
#=============================================================================================
#Data relying on the "Einkommens- und Verbrauchsstichprobe (EVS)" of 2023 which provides a representative picture of the living conditions of virtually the entire population in Germany
#Separating the 14,4% on the two categories 1. & 2. by calculatiing the proportion on the basis of the press release of Destatis:
'''
Mathematical approximation:
In 2023, households spent around 436€ on catgeory "Nahrungsmittel, Getränke und Tabakwaren" with 335€ a month on food, 75€ a month on drinks: 55% for non-alcoholic drinks (41,25€) and 45% for alcoholic drinks (33,75€)
Assign to my main categories:
1. Food and non-alcoholic beverages: 335€ + 41,25€ = 376,25€
2. Alcoholic beverages and tobacco: 436-376,25€ = 59,75€
-->Calculation of the percentage:
-->1. (376,25/436)*14,4 = 12,43%
-->2. (59,75/436)*14,4 = 1,97%
'''
'''
12 categories:
1. Food and non-alcoholic beverages: 12,43%
2. Alcoholic beverages and tobacco: 1,97%
3. Clothing and footwear: 3,7%
4. Housing, water, electricity, gas and other fuels: 37,5%
5. Furniture, furnishings, household equipment and routine household maintenance:4,5%
6. Health: 3,2%
7. Transport: 11,9%
8. Post and telecommunications: 4,7%
9. Recreation, entertainment and culture: 8,6%
10. Education:0,9%
11. Restaurants and accommodation services: 6,8%
12. Other goods and services: 3,8%
'''
#Consumption behaviour of an average german household based on EVS 2023
#----------------------------------------------------
#1. Define the expenditure weights based on EVS 2023
#----------------------------------------------------

evs_weights = pd.DataFrame({
    "Kategorie": [
        "Food and non-alcoholic beverages",
        "Alcoholic beverages and tobacco",
        "Clothing and footwear",
        "Housing, water, electricity, gas and other fuels",
        "Furniture, furnishings and household equipment",
        "Health",
        "Transport",
        "Communication",
        "Recreation and culture",
        "Education",
        "Restaurants and hotels",
        "Miscellaneous goods and services"
    ],
    "Gewicht": [
        12.43,
        1.97,
        3.7,
        37.5,
        4.5,
        3.2,
        11.9,
        4.7,
        8.6,
        0.9,
        6.8,
        3.8
    ]
})

#------------------------------------
#2. Defining three consumer profiles
#------------------------------------
'''
1. Average household: Uses the official EVS weights that I already created in step 1.
2. Food-focused household: Spends a larger proportion of its budget on food, for example because its a low income household in which food accounts for a larger proportion of the available budget
3. Mobility-focused household: Spends a larger proportion of its budget on transport and mobility., for example because it is a household with high commuting costs, its own car and a long jouney to work
'''
consumer_profiles = pd.DataFrame({
    "Category": evs_weights["Kategorie"],

    "Average household": evs_weights["Gewicht"],

    "Food-focused household": [
        30.00, 1.97, 3.70, 30.00, 4.50, 3.20,
        5.00, 4.70, 8.60, 0.90, 6.80, 0.63
    ],

    "Mobility-focused household": [
        10.00, 1.97, 3.00, 30.00, 3.50, 3.00,
        30.00, 4.00, 6.00, 0.90, 5.00, 2.63
    ]
})

#----------------------------------------------------------
#3. Calculate personal inflation for all consumer profiles
#----------------------------------------------------------
print("Columns in yearly_inflation:")
print(yearly_inflation.columns.tolist())

print("\nColumns in consumer_profiles:")
print(consumer_profiles.columns.tolist())
#Merge inflation rates with consumer profile weights
personal_inflation_data = yearly_inflation.merge(
    consumer_profiles,
    on="Category",
    how="left"
)

#Calculate weighted inflation for each consumer profile
profile_columns = [
    "Average household",
    "Food-focused household",
    "Mobility-focused household"
]

results = []

for profile in profile_columns:

    temp = (
        personal_inflation_data
        .assign(
            Weighted_Inflation=lambda x:
                x["Inflationsrate_YoY"] * x[profile] / 100
        )
        .groupby("Year")["Weighted_Inflation"]
        .sum()
        .reset_index()
    )

    temp = temp.rename(
        columns={"Weighted_Inflation": profile}
    )

    results.append(temp)

#Combine all three profiles into one DataFrame
personal_inflation_profiles = results[0]

for result in results[1:]:
    personal_inflation_profiles = personal_inflation_profiles.merge(
        result,
        on="Year"
    )

print("Personal inflation by consumer profile:")
print(personal_inflation_profiles)

'''
    Jahr  Average household  Food-focused household  Mobility-focused household
0   2016           0.359633                0.498398                    0.079822
1   2017           1.517459                1.705069                    1.799125
2   2018           1.715713                1.728938                    2.017429
3   2019           1.441461                1.358649                    1.401710
4   2020           0.541037                0.907326                   -0.045984
5   2021           2.760689                2.530124                    3.753136
6   2022           7.175246                7.971371                    8.032577
7   2023           5.871807                7.273703                    5.283631
8   2024           1.948292                1.936278                    1.714996
9   2025           1.841708                1.882061                    1.848295
10  2026           2.305342                1.747109                    3.209374
'''

#===========================
#4. Export analysis results
#===========================
#RQ1: Monthly and yearly inflation rates
main_categories.to_csv(
    "data/monthly_inflation.csv",
    index=False, #saves the dataframe index not as an extra column
    sep=";", #uses semicolon for separation
    decimal=",", #saves decimal numbers with german ,
    encoding="utf-8"
)

yearly_inflation.to_csv(
    "data/yearly_inflation.csv",
    index=False,
    sep=";",
    decimal=",",
    encoding="utf-8"
)

#RQ2: Highest inflation categories
highest_inflation.to_csv(
    "data/highest_inflation.csv",
    index=False,
    sep=";",
    decimal=",",
    encoding="utf-8"
)

top_3_inflation.to_csv(
    "data/top_3_inflation.csv",
    index=False,
    sep=";",
    decimal=",",
    encoding="utf-8"
)

highest_inflation_monthly.to_csv(
    "data/highest_inflation_monthly.csv",
    index=False,
    sep=";",
    decimal=",",
    encoding="utf-8"
)

price_comparison.to_csv(
    "data/price_comparison.csv",
    sep=";",
    decimal=",",
    encoding="utf-8"
)

#RQ3: Consumer profiles and personal inflation
consumer_profiles.to_csv(
    "data/consumer_profiles.csv",
    index=False,
    sep=";",
    decimal=",",
    encoding="utf-8"
)

personal_inflation_profiles.to_csv(
    "data/personal_inflation_profiles.csv",
    index=False,
    sep=";",
    decimal=",",
    encoding="utf-8"
)