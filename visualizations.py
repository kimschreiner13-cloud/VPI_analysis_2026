#Circle-Packing-Visualisierung
#Zeitreihenanalyse
#Persönlicher Inflationsrechner

from pathlib import Path
import pandas as pd
import plotly.express as px

#Determines the absolute directory path of this script and appends the "data" subfolder as a constant
DATA_DIR = Path(__file__).resolve().parent / "data"

#========================================================================================================================
#RQ1: How have consumer prices developed across the twelve main consumption categories in Germany between 2016 and 2026?
#========================================================================================================================
#Load monthly inflation data
def load_monthly_data(filename="monthly_inflation.csv"):
    #Combines the data directory and filename into the full file path
    file_path = DATA_DIR / filename
    df = pd.read_csv(
        file_path,                
        sep=";",                  #Semicolon as column delimiter
        decimal=",",              
        parse_dates=["Month"],    #Converts the "Month" column directly into datetime objects
        encoding="utf-8",         
    )
    #Sorts first by category, then chronologically by month, assigns a new row index starting at 0 (drop=True discards the old index)
    return df.sort_values(["Category", "Month"]).reset_index(drop=True)

#Development of consumer prices as a figure
def create_cpi_timeseries_fig(
    df,                                      #Input data
    categories=None,                         #None = show all categories
    year_range=(2016, 2026),
):
    #Unpacks the year_range tuple into the two variables start_year and end_year
    start_year, end_year = year_range
    #Filters all rows whose year in the "Month" column is between start_year and end_year
    filtered = df[df["Month"].dt.year.between(start_year, end_year)].copy()

    #Checks whether a list of categories was passed to implement later a dropdown
    if categories:
        #Keeps only rows whose value in the "Category" column is in that list
        filtered = filtered[filtered["Category"].isin(categories)]

    #Creates the interactive line chart with plotly.express
    fig = px.line(
        filtered,             #Uses the filtered data as the data source
        x="Month",           
        y="CPI",              
        color="Category",     #Draws a separate line in its own color for each category
        title=f"Consumer Price Index in Germany ({start_year}–{end_year})",
        labels={              #Replaces column names with readable labels on axes and legend
            "CPI": "Consumer Price Index (2020 = 100)",
            "Category": "Consumption Category",
        },
    )

    #Formats the hover tooltip to stay compact and informative
    fig.update_traces(
        hovertemplate=(
            "<b>%{fullData.name}</b><br>"   #Category name
            "Month: %{x|%b %Y}<br>"         #Formatted month and year (e.g. Jan 2020)
            "CPI: %{y:.2f}"                 #CPI value rounded to 2 decimal places
            "<extra></extra>"               #Hides the extra secondary trace label box
        )
    )

    #Adjusts the layout and interactivity of the chart
    fig.update_layout(
        hovermode="closest",                    #Shows only the single hovered line/point instead of all categories
        template="plotly_white",                #Uses a clean, light theme with a white background
        legend_title_text="Consumption Category", #Sets the legend title
    )
    return fig

#This block only runs when the file is executed directly
if __name__ == "__main__":
    #Loads the monthly inflation data using load_monthly_data()
    monthly_df = load_monthly_data()
    #Creates the CPI time series visualization (all categories, 2016–2026)
    fig_rq1 = create_cpi_timeseries_fig(monthly_df)
    #Displays the interactive chart (usually opens in the default browser)
    fig_rq1.show()

