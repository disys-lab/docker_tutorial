"""Question 2, the three charts.

    docker compose up -d
    open http://localhost:8513

Both datasets are loaded below. Pick whichever suits each chart, and say on
the page which one you used.
"""
import csv
import sys
import altair as alt
import pandas as pd
import streamlit as st

sys.path.insert(0, "data")
from load_reactor import load_reactor          # noqa: E402


def load(name):
    with open(f"data/orders/{name}", newline="") as f:
        return list(csv.DictReader(f))
@st.cache_data
def get_readings():
    return load_reactor("data/reactor_sample_5k.csv")

customers = load("Customer.csv")
orders = load("CustomerOrder.csv")
items = load("Item.csv")
order_items = load("Order_Item.csv")
readings = load_reactor("data/reactor_sample_5k.csv")

st.header("1. Over time")
st.write("**Question:** When during the 5,000 minutes of operation did the "
         "reactor temperature spike above its normal level of about 85 °C?")
st.caption("Dataset: data/reactor_sample_5k.csv (all 27 runs, laid end to end).")

chart_rows = []
for reading in readings:
    chart_rows.append({"Minute": reading["Timestamp_min"],
                       "Temperature (°C)": reading["Reactor_Temp_C"]})

st.line_chart(chart_rows, x="Minute", y="Temperature (°C)",
              x_label="Elapsed time (minutes)",
              y_label="Reactor temperature (°C)", color="#2f6f9f")

# chart_rows = []
# for ... :
#     chart_rows.append({"X": ..., "Y": ...})
# st.line_chart(chart_rows, x="X", y="Y")


st.header("2. Comparing categories")
st.write("**Question:** Which type of item sells the most units per year?")
st.caption("Dataset: data/orders/Item.csv (Item_AnnualSales, added up by "
           "Item_Description).")

counts = {}
for item in items:
    name = item["Item_Description"]
    if name in counts:
        counts[name] = counts[name] + int(item["Item_AnnualSales"])
    else:
        counts[name] = int(item["Item_AnnualSales"])

sales_rows = []
for name in counts:
    sales_rows.append({"Item type": name, "Units sold per year": counts[name]})

bars = alt.Chart(pd.DataFrame(sales_rows)).mark_bar(color="#2f6f9f").encode(
    x=alt.X("Units sold per year:Q", title="Units sold per year"),
    y=alt.Y("Item type:N", sort="-x", title=None),
    tooltip=["Item type", "Units sold per year"],
)
labels = bars.mark_text(align="left", dx=4).encode(text="Units sold per year:Q")
st.altair_chart(bars + labels, width="stretch")
# Counting by category is a dictionary and a loop:
# counts = {}
# for row in ... :
#     name = row["..."]
#     if name in counts:
#         counts[name] = counts[name] + 1
#     else:
#         counts[name] = 1


st.header("3. Your own chart")
st.write("**Question:** How often does the reactor run at its normal "
         "temperature, and how far do the unusual readings stray from it?")
st.caption("Dataset: data/reactor_sample_5k.csv (all 4,901 readings).")

hist_rows = []
for reading in readings:
    hist_rows.append({"Temp": reading["Reactor_Temp_C"]})

histogram = alt.Chart(pd.DataFrame(hist_rows)).mark_bar(color="#2f6f9f").encode(
    x=alt.X("Temp:Q", bin=alt.Bin(step=1), title="Temperature (°C)"),
    y=alt.Y("count():Q", title="Number of readings"),
    tooltip=[alt.Tooltip("Temp:Q", bin=alt.Bin(step=1), title="Temperature (°C)"),
             alt.Tooltip("count():Q", title="Readings")],
)
st.altair_chart(histogram, width="stretch")

normal = sum(1 for row in hist_rows if 84 <= row["Temp"] <= 86)
st.caption(f"{normal:,} of {len(hist_rows):,} readings "
           f"({100 * normal / len(hist_rows):.0f}%) are between 84 and 86 °C.")