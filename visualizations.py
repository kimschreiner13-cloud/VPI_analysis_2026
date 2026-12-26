from pathlib import Path #finds and manages file paths
import textwrap
import numpy as np #performs mathematical calculations
import pandas as pd
import plotly.colors as pc
import plotly.express as px
import plotly.graph_objects as go

#Determines the absolute directory path of this script and appends the "data" subfolder as a constant
DATA_DIR = Path(__file__).resolve().parent / "data"

#Generic loader usable for all datasets in DATA_DIR
def load_data(filename, parse_dates=None, sort_by=None):
    df = pd.read_csv(
        DATA_DIR / filename,
        sep=";",
        decimal=",",
        parse_dates=parse_dates,
        encoding="utf-8",
    )
    if sort_by:
        df = df.sort_values(sort_by)
    return df.reset_index(drop=True)

#========================================================================================================================
#RQ1: How have consumer prices developed across the twelve main consumption categories in Germany between 2016 and 2026?
#========================================================================================================================
#Development of consumer prices as a figure
def create_cpi_timeseries_fig(
    df,                                      #Input data
    categories=None,                         #None = show all categories (used later for dropdown)
    year_range=(2016, 2026),
):
    #Unpacks the year_range tuple into the two variables start_year and end_year
    start_year, end_year = year_range
    #Filters all rows whose year in the "Month" column is between start_year and end_year
    filtered = df[df["Month"].dt.year.between(start_year, end_year)].copy()

    #Applies the optional category filter (e.g. from a dropdown menu)
    if categories:
        filtered = filtered[filtered["Category"].isin(categories)]

    #Creates the interactive line chart with plotly.express
    fig = px.line(
        filtered,             #Uses the filtered data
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

#==================================================================================
#RQ2: Which consumption categories have experienced the strongest price increases?
#==================================================================================
#Computes tight, non-overlapping (x, y) positions for circles sorted largest-first
def _pack_circles(radii):
    #Place the largest circle at the center (0, 0)
    placed = [(0.0, 0.0, radii[0])]
    #Place the second circle right next to it, touching on the x-axis
    if len(radii) > 1:
        placed.append((radii[0] + radii[1], 0.0, radii[1]))

    #Place every remaining circle one by one
    for r in radii[2:]:
        best_pos = None
        best_dist = float("inf")
        #Check tangent positions for every pair of already placed circles
        for i in range(len(placed)):
            x1, y1, r1 = placed[i]
            d1 = r1 + r                      #Required center distance to circle i
            for j in range(i + 1, len(placed)):
                x2, y2, r2 = placed[j]
                d2 = r2 + r                  #Required center distance to circle j
                d = float(np.hypot(x2 - x1, y2 - y1))  #Distance between centers i and j
                #Skip pairs that are too far apart or nested (no valid tangent point)
                if d == 0 or d > d1 + d2 or d < abs(d1 - d2):
                    continue
                #Circle-circle intersection geometry to find the two tangent candidates
                a = (d1**2 - d2**2 + d**2) / (2 * d)
                h = np.sqrt(max(0.0, d1**2 - a**2))
                mx = x1 + a * (x2 - x1) / d
                my = y1 + a * (y2 - y1) / d
                dx = h * (y2 - y1) / d
                dy = h * (x2 - x1) / d

                for cx, cy in ((mx + dx, my - dy), (mx - dx, my + dy)):
                    #Skip candidates that overlap any already placed circle (1e-6 handles rounding)
                    if any(np.hypot(cx - px_, cy - py_) < r + pr - 1e-6 for px_, py_, pr in placed):
                        continue
                    #Keep the valid candidate closest to the center (squared distance avoids sqrt)
                    dist = cx**2 + cy**2
                    if dist < best_dist:
                        best_dist = dist
                        best_pos = (float(cx), float(cy))

        placed.append((best_pos[0], best_pos[1], r))
    return placed

#Creates a color-coded circle-packing chart
def create_circle_packing_fig(
    df,
    value_col="Preissteigerung_2016_2026",
    title="Cumulative Price Change by Category (Jan 2016 – Nov 2026)",
):
    #Keep only Category and the value column, dropping missing rows
    work = df[["Category", value_col]].dropna().copy()
    #Circle area is proportional to |value|, so radius scales with sqrt(|value|)
    work["radius"] = np.sqrt(work[value_col].abs().clip(lower=1.0)) #.abs: also negative price changes get a positive circle area
    #Sort largest-first so big circles sit in the middle and smaller ones fill gaps
    work = work.sort_values("radius", ascending=False).reset_index(drop=True)

    #Diverging color scale: blue (price drop) -> light gray (0%) -> yellow -> orange -> red (highest rise)
    v_min, v_max = float(work[value_col].min()), float(work[value_col].max())
    if v_min < 0 < v_max:
        z = -v_min / (v_max - v_min)         #Normalized position of 0% inside [v_min, v_max] because there is an asymmetric value range (not correct to simply set z=0,5)
        colorscale = [
            [0.0, "#2563eb"],                #Lowest (negative) value -> blue
            [z, "#f3f4f6"],                  #0% -> light gray
            [z + 0.35 * (1 - z), "#fde68a"], #Low-moderate increase -> yellow, 0.35 manually selected design parameter
            [z + 0.65 * (1 - z), "#fb923c"], #Elevated increase -> orange, 0.65 manually selected design parameter
            [1.0, "#dc2626"],                #Highest increase -> red
        ]
    else:
        #If all values are non-negative, use only the yellow -> orange -> red range
        colorscale = [[0.0, "#fde68a"], [0.5, "#fb923c"], [1.0, "#dc2626"]]

    span = v_max - v_min or 1.0
    #Calculate non-overlapping (x, y, r) coordinates for all circles
    circles = _pack_circles(work["radius"].tolist())
    theta = np.linspace(0, 2 * np.pi, 80)
    fig = go.Figure()

    #Loop through each data row and its matching (x, y, r) circle position simultaneously
    for row, (x, y, r) in zip(work.itertuples(index=False), circles):
        cat = row.Category                            #Category name of the current row
        val = float(getattr(row, value_col))          #Reads the value column dynamically by name
        #Normalize val to [0, 1] and look up its exact RGB fill color on the colorscale
        fill_color = pc.sample_colorscale(colorscale, [(val - v_min) / span])[0]
        #Shrink drawn radius slightly (4%) to leave a crisp gap between touching circles
        draw_r = r * 0.96

        #Draw the circle as a filled polygon trace (parametric circle: x + r*cos(t), y + r*sin(t))
        fig.add_trace(
            go.Scatter(
                x=x + draw_r * np.cos(theta),
                y=y + draw_r * np.sin(theta),
                fill="toself",
                mode="lines",
                name=cat,
                hoverinfo="skip",                   #Disables hover tooltip (names/values are already shown)
                line=dict(color="white", width=1.8),
                fillcolor=fill_color,
                opacity=0.95,
                showlegend=False,
            )
        )

        #Wrap full category name onto short lines so every name is readable inside its circle
        wrapped = "<br>".join(textwrap.wrap(cat, width=max(11, int(draw_r * 2.5))))
        font_size = max(8, min(12, int(draw_r * 1.75)))
        if draw_r < 3.0:
            #Tiny circle: add a small colored pill with white border so the full name stays legible
            fig.add_annotation(
                x=x, y=y,
                text=f"{cat}<br><b>{val:+.1f}%</b>",
                showarrow=False,
                font=dict(size=8, color="black"),
                bgcolor=fill_color,
                bordercolor="white",
                borderwidth=1,
                borderpad=3,
            )
        else:
            #Normal/large circle: center the wrapped name and bold percentage inside
            fig.add_annotation(
                x=x, y=y,
                text=f"{wrapped}<br><b>{val:+.1f}%</b>",
                showarrow=False,
                font=dict(size=font_size, color="black"),
            )

    #Invisible dummy trace solely to display the matching colorbar legend
    fig.add_trace(
        go.Scatter(
            x=[None], y=[None],
            mode="markers",
            hoverinfo="skip",
            showlegend=False,
            marker=dict(
                colorscale=colorscale,
                cmin=v_min,
                cmax=v_max,
                color=[v_min, v_max],
                colorbar=dict(title="Price change (%)", thickness=16, len=0.75),
            ),
        )
    )

    #Compute outer chart bounds with 6% margin so no circle gets clipped
    max_x = max(abs(x) + r for x, _, r in circles) * 1.06
    max_y = max(abs(y) + r for _, y, r in circles) * 1.06
    fig.update_xaxes(visible=False, range=[-max_x, max_x])
    fig.update_yaxes(visible=False, range=[-max_y, max_y], scaleanchor="x", scaleratio=1)
    fig.update_layout(title=title, template="plotly_white", height=680, hovermode=False)
    return fig

#Creates a ranked grouped bar chart for the top_n highest-inflation categories per year
def create_top_inflation_fig(
    df,                                      #Input: top_3_inflation.csv (or highest_inflation.csv)
    top_n=3,                                 #1 = #1 category per year, 3 = top 3 (ready for dropdown)
    years=None,                              #None = all years (ready for dropdown)
):
    #Sort each year from highest to lowest inflation rate
    work = df.sort_values(["Year", "Inflation_Rate_YoY"], ascending=[True, False]).copy()
    #Optional year filter (e.g. from a dropdown menu)
    if years:
        work = work[work["Year"].isin(years)]
    #Assign Rank 1, 2, 3, ... within each year and keep only the requested top_n
    work["Rank"] = work.groupby("Year").cumcount() + 1
    work = work[work["Rank"] <= top_n] #takes only the top 3

    #Places the top_n bars evenly side by side and centered over each year tick
    width = min(0.6, 0.78 / top_n)
    work["x_pos"] = work["Year"] + (work["Rank"] - (top_n + 1) / 2) * width

    colors = px.colors.qualitative.D3
    fig = go.Figure()
    for i, (cat, group) in enumerate(work.groupby("Category", sort=True)):
        fig.add_trace(
            go.Bar(
                x=group["x_pos"],
                y=group["Inflation_Rate_YoY"],
                width=width * 0.92,
                name=cat,
                marker_color=colors[i % len(colors)],
                customdata=group[["Year", "Rank"]],
                hovertemplate=(
                    "<b>%{fullData.name}</b><br>"
                    "Year: %{customdata[0]} (Rank #%{customdata[1]})<br>"
                    "Avg. YoY Inflation: %{y:.2f}%"
                    "<extra></extra>"
                ),
            )
        )

    fig.update_layout(
        title=f"Top {top_n} Categories with Highest Average Annual Inflation Rate",
        xaxis=dict(title="Year", tickmode="array", tickvals=sorted(work["Year"].unique())),
        yaxis_title="Avg. YoY Inflation Rate (%)",
        barmode="overlay",                   #Bars already have non-overlapping x_pos values
        hovermode="closest",
        template="plotly_white",
        legend_title_text="Consumption Category",
    )
    return fig

#=============================================================================
#RQ3: How does individual consumption behaviour influence personal inflation?
#=============================================================================
PROFILE_COLORS = {
    "Average household": "#4b5563",           
    "Food-focused household": "#ea580c",      
    "Mobility-focused household": "#2563eb",  
}

#Creates a line chart comparing annual personal inflation across the three household profiles (for the report)
def create_personal_inflation_fig(df):       #Input: personal_inflation_profiles.csv
    profiles = [col for col in df.columns if col != "Year"]

    fig = go.Figure()
    for profile in profiles:
        #Average household with a dashed line so it reads clearly as the benchmark
        line_style = dict(
            color=PROFILE_COLORS.get(profile, "#6b7280"),
            width=2.8,
            dash="dash" if profile == "Average household" else "solid", #emphazise the average household
        )
        fig.add_trace(
            go.Scatter(
                x=df["Year"],
                y=df[profile],
                mode="lines+markers",
                name=profile,
                line=line_style,
                marker=dict(size=7),
                hovertemplate=(
                    "<b>%{fullData.name}</b><br>"
                    "Year: %{x}<br>"
                    "Personal Inflation: %{y:+.2f}%"
                    "<extra></extra>"
                ),
            )
        )

    #Add a subtle dotted 0% reference line
    fig.add_hline(y=0, line_dash="dot", line_color="gray")
    fig.update_layout(
        title="Personal Annual Inflation by Household Profile (2016–2026)",
        xaxis=dict(title="Year", tickmode="array", tickvals=sorted(df["Year"].unique())),
        yaxis_title="Weighted YoY Inflation Rate (%)",
        hovermode="closest",
        template="plotly_white",
        legend_title_text="Household Profile",
    )
    return fig

#Creates a compact heatmap showing expenditure weights (%) per category and household (for the report)
def create_profile_weights_heatmap(df):      #Input: consumer_profiles.csv
    #Sort descending by Average household so the largest budget items appear at the top
    work = df.sort_values("Average household", ascending=False).set_index("Category")

    fig = px.imshow(
        work,
        color_continuous_scale="Blues",
        aspect="auto",
        title="Expenditure Weights by Household Profile (EVS 2023)",
        labels={"x": "", "y": "", "color": "Share (%)"},
    )
    #Show exact percentage in every cell and place profile names along the top like a table
    fig.update_traces(
        texttemplate="%{z:.2f}%",
        hovertemplate="<b>%{x}</b><br>%{y}: %{z:.2f}%<extra></extra>",
    )
    fig.update_layout(
        xaxis=dict(side="top"),
        template="plotly_white",
        height=560,
    )
    return fig

#Runs only when this file is executed directly
if __name__ == "__main__":
    #RQ1: Monthly CPI time series for all 12 categories (2016–2026)
    monthly_df = load_data("monthly_inflation.csv", parse_dates=["Month"], sort_by=["Category", "Month"])
    fig_rq1 = create_cpi_timeseries_fig(monthly_df)
    fig_rq1.show()

    #RQ2a: Cumulative price change circle-packing chart (Jan 2016 – Nov 2026)
    price_df = load_data("price_comparison.csv")
    fig_rq2_circles = create_circle_packing_fig(price_df)
    fig_rq2_circles.show()

    #RQ2b: Top 3 categories with the highest average annual inflation rate per year
    top3_df = load_data("top_3_inflation.csv")
    fig_rq2_top3 = create_top_inflation_fig(top3_df)
    fig_rq2_top3.show()

    #RQ3a: Personal annual inflation comparison across the three household profiles
    personal_df = load_data("personal_inflation_profiles.csv")
    fig_rq3_inflation = create_personal_inflation_fig(personal_df)
    fig_rq3_inflation.show()

    #RQ3b: Heatmap of expenditure weights (%) per category and household profile
    weights_df = load_data("consumer_profiles.csv")
    fig_rq3_heatmap = create_profile_weights_heatmap(weights_df)
    fig_rq3_heatmap.show()
