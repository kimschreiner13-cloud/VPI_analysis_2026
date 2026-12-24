#Circle-Packing-Visualisierung
#Zeitreihenanalyse
#Persönlicher Inflationsrechner

import pandas as pd
import plotly.express as px

#========================================================================================================================
#RQ1: How have consumer prices developed across the twelve main consumption categories in Germany between 2016 and 2026?
#========================================================================================================================
#Load monthly inflation data
df=pd.read_csv(
    "data/monthly_inflation.csv",
    sep=";",
    decimal=",",
    parse_dates=["Monat"],
    encoding="utf-8"
)

#Development of consumer prices
fig_rq1 = px.line(
    df,
    x="Monat",
    y="VPI",
    color="Kategorie", #creates a line for each category
    title="Consumer Price Index in Germany (2016-2026)",
    labels={
        "Monat": "Month",
        "VPI": "Consumer Price Index (2020 = 100)",
        "Kategorie": "Consumption Category"
        }
)

fig_rq1.show()

