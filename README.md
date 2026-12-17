# Hotel Booking Demand: Data Analysis & Visualization

**Devixo Solutions AI/ML Internship Program | Task 01: Python Programming, Data Analysis & Visualization**

## Project Objective

To carry out a complete data analysis workflow in Python on a real-world dataset: load and understand the data, clean and preprocess it, perform exploratory and statistical analysis, create meaningful visualizations, and draw useful conclusions about hotel booking behavior, with a focus on cancellations, pricing and seasonality.

## Dataset Description

The dataset contains booking records for a **city hotel** and a **resort hotel** in Portugal. Each row is one booking, with information such as lead time, arrival date, length of stay, number of guests, market segment, deposit type, average daily rate and whether the booking was cancelled.

| | |
|---|---|
| **Name** | Hotel Booking Demand |
| **Source** | [Kaggle: jessemostipak/hotel-booking-demand](https://www.kaggle.com/datasets/jessemostipak/hotel-booking-demand) |
| **Original paper** | Antonio, Almeida & Nunes (2019), *Hotel booking demand datasets*, Data in Brief |
| **Raw size** | 119,390 rows x 32 columns |
| **Cleaned size** | see `notebook/Task_01_Data_Analysis.ipynb` (Part 2.7) |

## Technologies Used

- Python 3
- Google Colab / Jupyter Notebook
- GitHub
- Streamlit (bonus dashboard)

## Libraries Used

| Library | Purpose |
|---|---|
| Pandas | Data loading, cleaning, manipulation, analysis |
| NumPy | Numerical operations |
| Matplotlib | Visualizations |
| Seaborn | Statistical visualizations |
| Plotly | Interactive charts in the dashboard |
| Streamlit | Interactive dashboard |

## Project Workflow

```
Dataset Selection -> Data Loading -> Data Understanding -> Data Cleaning
-> Exploratory Data Analysis -> Statistical Analysis -> Data Visualization
-> Insights & Findings -> Conclusion -> Documentation -> GitHub Organization
```

**Data cleaning steps**
- Dropped the `company` column (about 94% missing)
- Filled missing `agent` (no agent), `children` (0) and `country` ("Unknown")
- Removed duplicate records
- Converted dates to datetime and text columns to categories
- Renamed unclear columns (for example `adr` to `avg_daily_rate`)
- Removed invalid records: zero guests, negative or extreme room rates, zero-night stays, undefined segments

**Analysis performed**: mean, median, mode, standard deviation, variance, outlier detection (IQR), correlation analysis and group comparisons.

**Visualizations (10)**: histogram, bar chart, pie chart, scatter plot, line chart, box plot, correlation heatmap, count plot, pair plot and violin plot.

## Major Findings

> Replace these lines with your five most important insights from the notebook output (Part 5).

- Insight 1: ...
- Insight 2: ...
- Insight 3: ...
- Insight 4: ...
- Insight 5: ...

The full list of 10+ insights is in the notebook and the PDF report.

## Project Structure

```
Week_01_Task_01/
├── dataset/
│   ├── hotel_bookings.csv
│   └── hotel_bookings_cleaned.csv
├── notebook/
│   └── Task_01_Data_Analysis.ipynb
├── images/
│   ├── visualization_01.png
│   └── ... (up to visualization_10.png)
├── report/
│   └── Task_01_Report.pdf
├── app/
│   └── app.py
├── requirements.txt
└── README.md
```

## How to Run the Project

**1. Clone the repository**
```bash
git clone https://github.com/Naughty000/Week_01_Task_01.git
cd Week_01_Task_01
pip install -r requirements.txt
```

**2. Run the notebook**
Open `notebook/Task_01_Data_Analysis.ipynb` in Google Colab or Jupyter Notebook and run all cells from top to bottom. Upload `dataset/hotel_bookings.csv` when prompted, or load it from the repository.

**3. Run the Streamlit dashboard (bonus)**
```bash
streamlit run app/app.py
```
The dashboard has filters (hotel, year, market segment, customer type, lead time), KPI cards, interactive charts, summary statistics, a correlation heatmap and key insights.

## Author

**Arooj Abbas**
AI/ML Internship, Devixo Solutions
GitHub: [Naughty000](https://github.com/Naughty000)
