# Assignment 4 template

Four folders, one per app. Each has its own `docker-compose.yml` and its own
`app/main.py`, and each runs on its own port so you can have them all open at
once.

| Folder         | What goes in it                      | Open                  |
|----------------|--------------------------------------|-----------------------|
| `Q1-customer/` | Question 1, customer dataset         | http://localhost:8511 |
| `Q1-reactor/`  | Question 1, reactor dataset          | http://localhost:8512 |
| `Q2/`          | Question 2, the three charts         | http://localhost:8513 |
| `Q3/`          | Question 3, broken chart and the fix | http://localhost:8514 |

## Running one

Go into the folder to start it as we have been doing. Use `cd` command to navigate to your folder and then execute the following command.

```bash
docker compose up -d
```

To view your visualization, open the link from the table above. 

If you want to bring down this question containers, you can stop it again with:

```bash
docker compose down
```

Repeat for each folder you are working on. Remember to bring down the container of each question before starting the next question.

## Editing

`app/` is mounted into the container. Edit `app/main.py` on your machine, save,
and the browser offers a rerun. You do not need to restart anything.

## The data

`data/` sits at the top of this template and is mounted read-only into every
app at `data/`, so your code reads it the same way in all four folders:

```python
with open("data/orders/Item.csv", newline="") as f:
    items = list(csv.DictReader(f))
```

For the reactor file use the supplied reader:

```python
import sys
sys.path.insert(0, "data")
from load_reactor import load_reactor

readings = load_reactor("data/reactor_sample_5k.csv")
```

Each reading comes back as a dictionary with the numbers already converted:

```python
{"Timestamp_min": 0, "Reactor_Temp_C": 85.0,
 "Pressure_atm": 3.2, "Reactor_Run_ID": "1"}
```

## Charts take a list of dictionaries

Build the rows first, then draw:

```python
chart_rows = []
for reading in readings:
    chart_rows.append({"Minute": reading["Timestamp_min"],
                       "Temperature": reading["Reactor_Temp_C"]})

st.line_chart(chart_rows, x="Minute", y="Temperature")
```

## What to submit

Submit the whole template folder with your code in it, plus the screenshots and
`README.md` the assignment asks for. Keep the folder names as they are.

##Question 1: The dashboards
Reactor dataset (Q1-reactor)

My question: Which reactor runs go above a safe temperature, and when?

Sidebar: I used a multiselect to pick which runs to look at, a slider to set the alarm limit in °C, and a toggle to show or hide the pressure chart. The run picker changes which readings show up, and the slider changes what counts as "over the limit."
Metrics: readings shown, peak temperature, minutes over the limit (plus what percent of readings that is), and how many of the selected runs went over.
Layout: I split the charts into two tabs. The first tab has the temperature and pressure charts next to each other in columns. The second tab has a bar chart of minutes over the limit for each run.
Hidden table: the table behind the bar chart is in an expander, so it only shows up if you click it.
Customer dataset (Q1-customer)

My question: Which carriers ship our orders late?

Sidebar: a multiselect for carriers and a date slider for the order date. Both of them filter the orders on the page.
Metrics: number of orders, number of customers, late orders (with the percent), and the worst delay in days.
Layout: two tabs again. "Late orders by carrier" has a stacked bar showing on-time vs. late orders for each carrier. "Order by order" has two charts side by side: one compares the date each customer asked for with the date it actually shipped, and the other shows how many days late each order was.
Hidden table: one expander shows the per-carrier table behind the bar chart, and another shows every order on the page.

##Question 2: The charts
1. Over time
Question: When during the 5,000 minutes of operation did the reactor temperature spike above its normal level of about 85 °C?
Encoding: Position on the x-axis is time in minutes, and position on the y-axis is temperature in °C. The line is one color (blue) and the color doesn't mean anything. A line chart doesn't use length.
Rejected: An area chart. Shading under the line makes it look like the area means a total, which doesn't make sense for temperature. It would also need the axis to start at zero, which would flatten the spikes I'm trying to show.
2. Comparing categories
Question: Which type of item sells the most units per year?
Encoding: Position on the y-axis is the item type, sorted from biggest to smallest. Bar length is units sold per year, all on the same axis. The bars are all one color, so color doesn't mean anything.
Rejected: A pie chart. It's harder to compare angles and slice sizes than bar lengths, and Neckwear and Outerwear would be slivers too small to see or label.
3. Chart of my own choosing
Question: How often does the reactor run at its normal temperature, and how far off do the unusual readings get?
Encoding: Position on the x-axis is temperature, grouped into 1 °C bins. Bar height is how many readings fall in each bin. The bars are one color and color doesn't mean anything. What it shows: about 60% of readings are between 84 and 86 °C, with a long tail up to 110 °C and a smaller one down to about 60 °C.
Rejected: A box plot. It sums the data up in five numbers, so you can't see that most readings pile up at 85 °C or that there's one hot tail and one cold tail.

##Question 3: Break the rules, then fix them

Both charts use the same data: annual unit sales for the 20 items in Item.csv.

What's wrong with the broken chart (screenshots/Q1-customer3_broken.png)
Pie chart with way too many slices. There are 20 slices and most of them are tiny, so you can't compare them or tell which items sell the most.
Chartjunk. The drop shadow and pulled-out slices are just decoration. They make the chart harder to read and don't add any information.
Color legend instead of labels. You have to match 20 rainbow colors to a small legend, some of the colors look almost the same, and there's no title, no numbers, and nothing saying what's being measured.
What I changed in the fixed chart (screenshots/Q3_fixed.png)
Switched to a sorted bar chart. The bars all start at zero on the same axis, so you can compare them by length and read the ranking from top to bottom. I showed the top 8 items because the other 12 only add up to about 3% of sales.
Took out the decoration. No shadow, no pulled-out slices, and just one color since color isn't standing for anything.
Added labels, numbers, and a title. Each bar has its item ID and type, the value is printed at the end, the axis says what it measures, and the title says the main point: two items (71 and 121332-0036) make up about three quarters of all sales.