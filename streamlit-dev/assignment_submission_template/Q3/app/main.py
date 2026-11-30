"""Question 3, the broken chart and the fixed one.

    docker compose up -d
    open http://localhost:8514

Draw both versions on this page so you can screenshot them.
"""
import csv
import sys
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

BLUE = "#2f6f9f"

st.set_page_config(page_title="Question 3", layout="centered")


@st.cache_data
def get_items():
    items = pd.read_csv("data/orders/Item.csv", dtype={"Item_ID": str})
    items = items.rename(columns={"Item_Description": "Type",
                                  "Item_AnnualSales": "Annual sales"})
    items["Annual sales"] = items["Annual sales"].astype(int)
    return items


items = get_items()

st.title("Question 3: Break the Rules, Then Fix Them")
st.write("Both charts use the same data: annual unit sales for each of the 20 "
         "items in data/orders/Item.csv.")


# ---------------------------------------------------------------------------
def q3_pair2_broken(items):
    fig, ax = plt.subplots(figsize=(6, 3.6))
    ax.pie(items["Annual sales"], explode=[0.1] * len(items),
           shadow=True, startangle=90, colors=plt.cm.gist_rainbow(
               [i / len(items) for i in range(len(items))]))
    ax.legend(items["Item_ID"], loc="center left", bbox_to_anchor=(1, 0.5),
              fontsize=6)
    return fig


st.header("The broken chart")
st.pyplot(q3_pair2_broken(items))

st.markdown(
    "**What is wrong with it**\n\n"
    "1. **A pie chart with far too many slices.** Twenty slices means most are "
    "thin slivers, and people cannot compare angles or areas accurately, so it "
    "is impossible to rank the items or tell how big any slice is.\n"
    "2. **Decoration that adds nothing (chartjunk).** The drop shadow and the "
    "exploded slices add visual noise, distort the shape, and carry no "
    "information.\n"
    "3. **A colour legend instead of direct labels.** The reader has to match "
    "20 rainbow colours back to a tiny legend, several colours look alike, and "
    "there is no title, no values and no indication of what is being measured."
)


# ---------------------------------------------------------------------------
def q3_pair2_fixed(items):
    top = items.nlargest(8, "Annual sales").sort_values("Annual sales")
    labels = top["Item_ID"] + " (" + top["Type"] + ")"
    fig, ax = plt.subplots(figsize=(6, 3.6))
    bars = ax.barh(labels, top["Annual sales"], color=BLUE)
    ax.bar_label(bars, labels=[f"{v:,}" for v in top["Annual sales"]], padding=4)
    ax.set_xlim(0, top["Annual sales"].max() * 1.15)
    ax.set_title("Two items make up most annual sales", loc="left",
                 fontweight="bold")
    ax.set_xlabel("Units sold per year (top 8 of 20 items)")
    ax.spines[["top", "right"]].set_visible(False)
    return fig


st.header("The fixed chart")
st.pyplot(q3_pair2_fixed(items))

st.markdown(
    "**What I changed**\n\n"
    "1. **Pie replaced with a sorted bar chart.** Each item is a bar on one "
    "shared, zero-based axis, so lengths can be compared exactly and the "
    "ranking reads top to bottom. Only the 8 largest items are shown, because "
    "the other 12 together are only about 3% of sales.\n"
    "2. **Decoration removed.** No shadow, no exploded slices, no extra chart "
    "borders. One plain blue, because colour does not stand for anything here.\n"
    "3. **Direct labels, values and a title.** Each bar is labelled with its "
    "item ID and type, its value is printed at the end, the axis says what is "
    "measured, and the title states the finding."
)