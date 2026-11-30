"""Question 1, customer dataset.

    docker compose up -d
    open http://localhost:8511
"""
import csv
from datetime import date

import altair as alt
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Shipping performance", layout="wide")


@st.cache_data
def load(name):
    with open(f"data/orders/{name}", newline="") as f:
        return list(csv.DictReader(f))


customers = load("Customer.csv")
orders = load("CustomerOrder.csv")
items = load("Item.csv")
order_items = load("Order_Item.csv")


def to_date(text):
    return date.fromisoformat(text)


# Join each order to its customer, and work out how late it shipped.
customer_by_num = {c["Customer_Num"]: c for c in customers}
units_by_order = {}
for line in order_items:
    num = line["Order_Num"]
    units_by_order[num] = units_by_order.get(num, 0) + int(line["Item_Qty"])

rows = []
for order in orders:
    customer = customer_by_num[order["Customer_Num"]]
    days_late = (to_date(order["Order_ActualShipDate"])
                 - to_date(order["Order_ReqShipDate"])).days
    rows.append({
        "Order": order["Order_Num"],
        "Order date": to_date(order["Order_Date"]),
        "Customer": f'{customer["Customer_FirstName"]} {customer["Customer_LastName"]}',
        "State": customer["Customer_State"],
        "Carrier": order["Order_Carrier"].strip("* ").strip(),
        "Requested": to_date(order["Order_ReqShipDate"]),
        "Shipped": to_date(order["Order_ActualShipDate"]),
        "Units": units_by_order.get(order["Order_Num"], 0),
        "Days late": days_late,
        "Late": days_late > 0,
    })

carriers = sorted({row["Carrier"] for row in rows})
first_day = min(row["Order date"] for row in rows)
last_day = max(row["Order date"] for row in rows)


st.header("Which carriers ship our orders late?")
st.write(
    "Dataset: the warehouse tables in **data/orders/**: CustomerOrder.csv "
    "joined to Customer.csv, with units counted from Order_Item.csv. An order "
    "is late when it shipped after the date the customer asked for."
)


# 1. The sidebar. Two widgets of different types, and both change the page.
st.sidebar.title("Filters")
chosen = st.sidebar.multiselect("Carrier", carriers, default=carriers)
date_range = st.sidebar.slider(
    "Order date", min_value=first_day, max_value=last_day,
    value=(first_day, last_day), format="MMM D")

shown = []
for row in rows:
    if row["Carrier"] in chosen and date_range[0] <= row["Order date"] <= date_range[1]:
        shown.append(row)

if not shown:
    st.warning("No orders match these filters. Add a carrier or widen the dates.")
    st.stop()


# 2. Four metrics. All of them change with the sidebar.
late = [row for row in shown if row["Late"]]
a, b, c = st.columns(3)
a.metric("Orders", len(shown))
b.metric("Customers", len({row["Customer"] for row in shown}))
c.metric("Late orders", len(late),
         delta=f"{100 * len(late) / len(shown):.0f}% of orders",
         delta_color="inverse")



# Per-carrier summary, which is the table behind the first chart.
per_carrier = []
for carrier in chosen:
    mine = [row for row in shown if row["Carrier"] == carrier]
    if mine:
        per_carrier.append({
            "Carrier": carrier,
            "Orders": len(mine),
            "Late orders": sum(1 for row in mine if row["Late"]),
            "On-time orders": sum(1 for row in mine if not row["Late"]),
            "Total days late": sum(row["Days late"] for row in mine),
        })
per_carrier.sort(key=lambda row: row["Orders"], reverse=True)


# 3. Charts laid out in tabs, with two columns inside the second tab.
tab_one, tab_two = st.tabs(["Late orders by carrier", "Order by order"])

stacked = []
for row in per_carrier:
    stacked.append({"Carrier": row["Carrier"], "Status": "On time",
                    "Orders": row["On-time orders"]})
    stacked.append({"Carrier": row["Carrier"], "Status": "Late",
                    "Orders": row["Late orders"]})

with tab_one:
    st.subheader("Orders per carrier, on time vs. late")
    chart = alt.Chart(pd.DataFrame(stacked)).mark_bar().encode(
        x=alt.X("Orders:Q", title="Number of orders",
                axis=alt.Axis(tickMinStep=1)),
        y=alt.Y("Carrier:N", sort=[r["Carrier"] for r in per_carrier],
                title=None),
        color=alt.Color("Status:N",
                        scale=alt.Scale(domain=["On time", "Late"],
                                        range=["#9db4c8", "#b42318"]),
                        title=None),
        order=alt.Order("Status:N", sort="descending"),
        tooltip=["Carrier", "Status", "Orders"],
    )
    st.altair_chart(chart, width="stretch")
    st.caption("Grey is on time, red is late. Longest bar = most orders.")

with tab_two:
    left, right = st.columns(2)

    # Requested ship date vs. actual ship date, one row per order.
    timeline_rows = []
    for row in sorted(shown, key=lambda r: r["Order date"]):
        timeline_rows.append({
            "Order": f'{row["Order"]} · {row["Carrier"]}',
            "Requested": row["Requested"],
            "Shipped": row["Shipped"],
            "Days late": row["Days late"],
        })
    frame = pd.DataFrame(timeline_rows)
    base = alt.Chart(frame).encode(y=alt.Y("Order:N", sort=None, title=None))
    gap = base.mark_rule(color="#9db4c8", strokeWidth=3).encode(
        x=alt.X("Requested:T", title="Ship date"), x2="Shipped:T")
    asked = base.mark_circle(size=90, color="#9db4c8").encode(x="Requested:T")
    sent = base.mark_circle(size=90).encode(
        x="Shipped:T",
        color=alt.condition("datum['Days late'] > 0",
                            alt.value("#b42318"), alt.value("#2f6f9f")),
        tooltip=["Order", "Requested:T", "Shipped:T", "Days late"])
    with left:
        st.subheader("Requested vs. actual ship date")
        st.altair_chart(gap + asked + sent, width="stretch")
        st.caption("Grey dot = date the customer asked for. Coloured dot = "
                   "date it shipped (red if late). The bar between is the delay.")

    with right:
        st.subheader("Days late, by order date")
        dots = alt.Chart(pd.DataFrame(shown)).mark_circle(size=120).encode(
            x=alt.X("Order date:T", title="Order date"),
            y=alt.Y("Days late:Q", title="Days shipped after the requested date"),
            color=alt.condition("datum['Days late'] > 0",
                                alt.value("#b42318"), alt.value("#9db4c8")),
            tooltip=["Order", "Customer", "Carrier", "Order date", "Days late"],
        )
        st.altair_chart(dots, width="stretch")
        st.caption("Dots on the zero line shipped on time.")


# 4. The rows behind the carrier chart, hidden until the user asks.
with st.expander("Show the table behind the carrier chart"):
    st.dataframe(per_carrier, width="stretch", hide_index=True)
with st.expander("Show every order on the page"):
    st.dataframe(shown, width="stretch", hide_index=True)