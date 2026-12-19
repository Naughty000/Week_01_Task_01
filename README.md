# Hotel Booking Demand: Data Analysis and Visualization

This is my submission for Task 01 of the Devixo Solutions AI/ML Internship Program. I picked a large public hotel bookings dataset, cleaned it, explored it, and tried to answer a simple question: who cancels, and when?

Notebook: [notebook/Task_01_Data_Analysis.ipynb](notebook/Task_01_Data_Analysis.ipynb) (you can also [open it in Colab](https://colab.research.google.com/github/Naughty000/Week_01_Task_01/blob/main/notebook/Task_01_Data_Analysis.ipynb))
Report: [report/Task_01_Report.pdf](report/Task_01_Report.pdf)
Live dashboard: [arooj-hotel-booking-dashboard.streamlit.app](https://arooj-hotel-booking-dashboard.streamlit.app/)
Dashboard demo video: [watch it below](#dashboard)

## Why this dataset

I chose Hotel Booking Demand from Kaggle ([link](https://www.kaggle.com/datasets/jessemostipak/hotel-booking-demand)). It has about 119,000 bookings from a city hotel and a resort hotel in Portugal, so it is far past the 500-row minimum. It also arrives messy, which suits the cleaning part of the task: missing values, thousands of duplicate rows, a date stored as text, and a few impossible entries such as bookings with zero guests or a negative room price.

The data comes from a 2019 paper by Antonio, Almeida and Nunes in *Data in Brief*.

<details>
<summary>Main columns</summary>

| Column | Meaning |
|---|---|
| hotel | City Hotel or Resort Hotel |
| is_cancelled | 1 if the booking was cancelled |
| lead_time | Days between booking and arrival |
| arrival_year, arrival_month, arrival_week, arrival_day | Arrival date, split up |
| weekend_nights, week_nights | Nights stayed |
| adults, children, babies | Guests |
| meal | Meal package |
| country | Guest's country |
| market_segment, distribution_channel | How the booking was made |
| is_repeated_guest | 1 if the guest stayed before |
| previous_cancellations | Earlier cancellations by this guest |
| deposit_type | No Deposit, Refundable or Non Refund |
| customer_type | Transient, Contract, Group or Transient-Party |
| avg_daily_rate | Average price per night |
| special_requests | Number of special requests |
| total_guests, total_nights | Added by me during cleaning |

</details>

## Loading and understanding the data

I loaded the CSV with pandas, looked at the first and last rows and a random sample, and checked the shape, column names, data types and missing values. The raw data has 119,390 rows and 32 columns.

<!-- CODE AND OUTPUT SCREENSHOTS: upload these files to images/, then delete this line and the closing line of this block.
<table>
<tr>
<td><img src="images/code_loading.png" width="440"><br>Code: loading the data</td>
<td><img src="images/output_head.png" width="440"><br>First rows of the dataset</td>
</tr>
<tr>
<td colspan="2"><img src="images/output_info.png" width="700"><br>Structure of the dataset (data types and non-null counts)</td>
</tr>
</table>
END OF BLOCK -->

## Cleaning the data

I kept the original DataFrame untouched and cleaned a copy, so the before and after numbers can be compared. The decisions that mattered most:

| Problem | What I did | Why |
|---|---|---|
| `company` was about 94% empty | Dropped the column | Filling that much would mean inventing data |
| `agent` had gaps | Filled with 0 | A missing agent means the guest booked without one |
| `children` had 4 gaps | Filled with 0 | 0 is by far the most common value |
| `country` had a few gaps | Filled with "Unknown" | Guessing a guest's country would be wrong |
| Duplicate rows | Removed them | There is no booking ID, so rows identical in every column were treated as repeats |
| Dates stored as text | Converted to datetime | Needed for any time-based analysis |
| Unclear names such as `adr` | Renamed to `avg_daily_rate` | Easier to read |
| Zero guests, negative or extreme prices, zero-night stays | Removed these rows | They cannot be real stays |

Zero-price stays were kept, since they are probably complimentary bookings and not errors.

<!-- CODE AND OUTPUT SCREENSHOTS: upload these files to images/, then delete this line and the closing line of this block.
<table>
<tr>
<td><img src="images/output_missing.png" width="440"><br>Missing values found in the raw data</td>
<td><img src="images/output_cleaning_summary.png" width="440"><br>Before and after cleaning</td>
</tr>
<tr>
<td><img src="images/code_cleaning.png" width="440"><br>Code: missing values and duplicates</td>
<td><img src="images/code_dtypes.png" width="440"><br>Code: data types, renaming and invalid values</td>
</tr>
</table>
END OF BLOCK -->

## Analysis

For the numeric columns I calculated the mean, median, mode, range, standard deviation and variance. I compared the mean with the median to see where a few extreme values were pulling the average, and used the IQR rule to count outliers. I kept the outliers, because a booking made 500 days ahead is unusual but real.

I also built a correlation matrix and compared cancellation rates and prices across hotels, months, market segments, deposit types and customer types.

<!-- CODE AND OUTPUT SCREENSHOTS: upload these files to images/, then delete this line and the closing line of this block.
<table>
<tr>
<td><img src="images/code_eda.png" width="440"><br>Code: descriptive statistics</td>
<td><img src="images/output_stats.png" width="440"><br>Descriptive statistics table</td>
</tr>
<tr>
<td><img src="images/code_corr.png" width="440"><br>Code: outliers and correlation</td>
<td><img src="images/output_correlation.png" width="440"><br>Correlation matrix</td>
</tr>
</table>
END OF BLOCK -->

## Charts

Ten charts, all saved in the `images/` folder.

<table>
<tr>
<td><img src="images/Visualization_01.png" width="440"><br>Lead time histogram</td>
<td><img src="images/Visualization_02.png" width="440"><br>Cancellation rate by deposit type</td>
</tr>
<tr>
<td><img src="images/Visualization_03.png" width="440"><br>Bookings by market segment</td>
<td><img src="images/Visualization_04.png" width="440"><br>Lead time against room rate</td>
</tr>
<tr>
<td><img src="images/Visualization_05.png" width="440"><br>Average room rate by month</td>
<td><img src="images/Visualization_06.png" width="440"><br>Room rate by hotel</td>
</tr>
<tr>
<td><img src="images/Visualization_07.png" width="440"><br>Correlation heatmap</td>
<td><img src="images/Visualization_08.png" width="440"><br>Bookings per month</td>
</tr>
<tr>
<td><img src="images/Visualization_09.png" width="440"><br>Pair plot of the main variables</td>
<td><img src="images/Visualization_10.png" width="440"><br>Room rate by customer type</td>
</tr>
</table>

<!-- CODE AND OUTPUT SCREENSHOTS: upload this file to images/, then delete this line and the closing line of this block.
<img src="images/code_plots.png" width="700"><br>Code used to draw the charts
END OF BLOCK -->

## Main findings

These are the five I think matter most. The full list of 15 insights is in Part 5 of the notebook.

1. About 27.7% of bookings are cancelled, so roughly 3 in every 10 reservations never turn into a stay.
2. Non Refund deposits have a cancellation rate of 94.7%, against 26.9% for No Deposit and 24.3% for Refundable. This is the opposite of what I expected. It is a small group (1,037 bookings) and I did not find out why it happens.
3. Cancelled bookings were made earlier: 106 days ahead on average, compared with 71 days for bookings that were kept.
4. Repeat guests cancel far less often than first-time guests (8.2% against 28.4%).
5. August is both the busiest month (11,190 bookings) and the most expensive (average daily rate 151.75). January is the quietest and cheapest (4,638 bookings, 70.88).

Other results in the notebook: Online TA bookings cancel 35.5% of the time while Complementary ones cancel 12.2%, the City Hotel makes up 61.2% of bookings, and Portugal is the top guest country at 31.0%.

<!-- CODE AND OUTPUT SCREENSHOTS: upload this file to images/, then delete this line and the closing line of this block.
The notebook prints all 15 insights at the end:
<img src="images/output_insights.png" width="700">
END OF BLOCK -->

## Dashboard

I also built a Streamlit dashboard (`app/app.py`). The sidebar filters by hotel, year, market segment, customer type and lead time, and every number and chart follows those filters. It has six tabs: Overview, Cancellations, Pricing and demand, Statistics, Explore and Data. The Explore tab has a chart builder, a lookup of how often similar past bookings were cancelled, a group comparison, an animated month-by-month chart and a world map. The filtered data can be downloaded as a CSV.

Live dashboard: [open it here](https://arooj-hotel-booking-dashboard.streamlit.app/). Free apps go to sleep when nobody has used them for a while, so the first load can take about 30 seconds.

Demo video:

https://github.com/user-attachments/assets/a2c10204-b074-412b-85de-ee282fea57a0

<img src="images/main_dashboard_top.png" width="900"><br>Dashboard header, filters and summary cards

<table>
<tr>
<td><img src="images/overview_tab_01.png" width="440"><br>Overview tab, part 1</td>
<td><img src="images/overview_tab_02.png" width="440"><br>Overview tab, part 2</td>
</tr>
<tr>
<td><img src="images/cancellation_tab_01.png" width="440"><br>Cancellations tab, part 1</td>
<td><img src="images/cancellation_tab_02.png" width="440"><br>Cancellations tab, part 2</td>
</tr>
<tr>
<td><img src="images/cancellation_tab_03.png" width="440"><br>Cancellations tab, part 3</td>
<td><img src="images/Pricing%26Deman_tab_01.png" width="440"><br>Pricing and demand tab, part 1</td>
</tr>
<tr>
<td><img src="images/pricing%26demand_tab_02.png" width="440"><br>Pricing and demand tab, part 2</td>
<td><img src="images/statistics_tab_01.png" width="440"><br>Statistics tab, part 1</td>
</tr>
<tr>
<td><img src="images/statistics_tab_02.png" width="440"><br>Statistics tab, part 2</td>
<td><img src="images/statistics_tab_03.png" width="440"><br>Statistics tab, part 3</td>
</tr>
<tr>
<td colspan="2"><img src="images/data_tab_01.png" width="700"><br>Data tab</td>
</tr>
</table>

<!-- EXPLORE TAB SCREENSHOTS: upload these files to images/, then delete this line and the closing line of this block.
<table>
<tr>
<td><img src="images/explore_tab_01.png" width="440"><br>Explore tab: chart builder</td>
<td><img src="images/explore_tab_02.png" width="440"><br>Explore tab: world map</td>
</tr>
</table>
END OF BLOCK -->

## Running it

To use the notebook, open it in Colab with the link at the top and run the cells in order. If the dataset is not found, upload `dataset/hotel_bookings.csv` in the Colab file panel.

To run everything on your own machine:

```bash
git clone https://github.com/Naughty000/Week_01_Task_01.git
cd Week_01_Task_01
pip install -r requirements.txt
jupyter notebook notebook/Task_01_Data_Analysis.ipynb
```

For the dashboard, you can use the hosted version at https://arooj-hotel-booking-dashboard.streamlit.app/ without installing anything, or run it yourself:

```bash
streamlit run app/app.py
```

It opens at http://localhost:8501. The dashboard reads `dataset/hotel_bookings_cleaned.csv`, which the notebook creates at the end of the cleaning part.

## What is in the repository

```
Week_01_Task_01/
  dataset/     raw and cleaned CSV files
  notebook/    Task_01_Data_Analysis.ipynb
  images/      charts and dashboard screenshots
  report/      Task_01_Report.pdf and build_report.py
  app/         app.py (Streamlit dashboard)
  .streamlit/  config.toml (dashboard theme)
  requirements.txt
  README.md
```

Libraries used: pandas, NumPy, Matplotlib, Seaborn, Plotly and Streamlit, all in Python 3.

## Author

Arooj Abbas, AI/ML internship at Devixo Solutions
GitHub: [Naughty000](https://github.com/Naughty000)
