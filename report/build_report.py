"""
Builds Task_01_Report.pdf for the Devixo AI/ML internship, Task 01.

Put your screenshots in the images/ folder using the file names listed in
CODE_SHOTS, OUTPUT_SHOTS and GRAPH_SHOTS below, then run from the repo root:

    pip install reportlab
    python report/build_report.py

Any screenshot that is missing shows up as a dashed placeholder box.
"""
import io
import os

from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.lib.utils import ImageReader
from reportlab.platypus import (BaseDocTemplate, Flowable, Frame, Image, KeepTogether,
                                NextPageTemplate, PageBreak, PageTemplate, Paragraph,
                                Spacer, Table, TableStyle)
from reportlab.platypus.tableofcontents import TableOfContents

# ----------------------------------------------------------------- settings
STUDENT = "Arooj Abbas"
DOMAIN = "AI/ML"
DATE = "17 December 2026"
REPO = "https://github.com/Naughty000/Week_01_Task_01"
LIVE_APP = "https://arooj-hotel-booking-dashboard.streamlit.app/"

# Copy these three numbers from your notebook (Part 2.3, 2.6 and 2.7).
# Leave as None and the report will show "[add from notebook]".
DUPLICATES_REMOVED = None   # e.g. 31994
INVALID_ROWS_REMOVED = None  # e.g. 650
CLEAN_ROWS = 86625          # City Hotel 53,036 + Resort Hotel 33,589 from the dashboard; check against df_clean.shape
CLEAN_COLS = 35             # check this against df_clean.shape

HERE = os.path.dirname(os.path.abspath(__file__))
IMAGE_DIR = os.path.join(HERE, "..", "images")
OUT_FILE = os.path.join(HERE, "Task_01_Report.pdf")

NAVY = colors.HexColor("#1F3A5F")
LIGHT = colors.HexColor("#EEF2F7")
GREY = colors.HexColor("#666666")


def fill(v):
    return f"{v:,}" if isinstance(v, int) else "[add from notebook]"


CODE_SHOTS = [
    ("code_loading.png", "Importing libraries, loading the dataset and showing records (Part 1)"),
    ("code_cleaning.png", "Handling missing values and duplicates (Part 2)"),
    ("code_dtypes.png", "Correcting data types, renaming columns and checking invalid values (Part 2)"),
    ("code_eda.png", "Descriptive statistics, mean, median, mode and standard deviation (Part 3)"),
    ("code_corr.png", "Outlier detection and correlation analysis (Part 3)"),
    ("code_plots.png", "Code used to draw the visualizations (Part 4)"),
]
OUTPUT_SHOTS = [
    ("output_head.png", "First five records of the dataset"),
    ("output_info.png", "Structure of the dataset (df.info)"),
    ("output_missing.png", "Missing values table"),
    ("output_cleaning_summary.png", "Summary before and after cleaning"),
    ("output_stats.png", "Descriptive statistics table"),
    ("output_correlation.png", "Correlation matrix"),
    ("output_insights.png", "The 15 insights printed by the notebook"),
]
GRAPH_SHOTS = [
    ("visualization_01.png", "Figure 1. Histogram of booking lead time"),
    ("visualization_02.png", "Figure 2. Cancellation rate by deposit type"),
    ("visualization_03.png", "Figure 3. Share of bookings by market segment"),
    ("visualization_04.png", "Figure 4. Lead time against average daily rate"),
    ("visualization_05.png", "Figure 5. Average daily rate by arrival month"),
    ("visualization_06.png", "Figure 6. Average daily rate by hotel"),
    ("visualization_07.png", "Figure 7. Correlation heatmap"),
    ("visualization_08.png", "Figure 8. Bookings by arrival month"),
    ("visualization_09.png", "Figure 9. Pair plot of the main variables"),
    ("visualization_10.png", "Figure 10. Average daily rate by customer type"),
]
DASHBOARD_SHOTS = [
    ("main_dashboard_top.png", "Dashboard header, filters and summary cards"),
    ("overview_tab_01.png", "Overview tab, part 1"),
    ("overview_tab_02.png", "Overview tab, part 2"),
    ("cancellation_tab_01.png", "Cancellations tab, part 1"),
    ("cancellation_tab_02.png", "Cancellations tab, part 2"),
    ("cancellation_tab_03.png", "Cancellations tab, part 3"),
    ("Pricing&Deman_tab_01.png", "Pricing and demand tab, part 1"),
    ("pricing&demand_tab_02.png", "Pricing and demand tab, part 2"),
    ("statistics_tab_01.png", "Statistics tab, part 1"),
    ("statistics_tab_02.png", "Statistics tab, part 2"),
    ("statistics_tab_03.png", "Statistics tab, part 3"),
    ("data_tab_01.png", "Data tab"),
    ("explore_tab_01.png", "Explore tab: chart builder"),
    ("explore_tab_02.png", "Explore tab: compare groups, table"),
    ("explore_tab_03.png", "Explore tab: compare groups, chart"),
    ("explore_tab_04.png", "Explore tab: animated view"),
    ("explore_tab_05.png", "Explore tab: world map"),
    ("explore_tab_06.png", "Explore tab: quick answers"),
]

# ------------------------------------------------------------------- styles
ss = getSampleStyleSheet()
BODY = ParagraphStyle("Body", parent=ss["Normal"], fontName="Helvetica", fontSize=10.5,
                      leading=15, alignment=TA_JUSTIFY, spaceAfter=7)
H1 = ParagraphStyle("H1", parent=ss["Heading1"], fontName="Helvetica-Bold", fontSize=16,
                    textColor=NAVY, spaceBefore=14, spaceAfter=8, keepWithNext=1)
H2 = ParagraphStyle("H2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=12,
                    textColor=NAVY, spaceBefore=8, spaceAfter=5, keepWithNext=1)
CAP = ParagraphStyle("Cap", parent=BODY, fontSize=9, leading=12, textColor=GREY,
                     alignment=TA_CENTER, spaceAfter=12)
CELL = ParagraphStyle("Cell", parent=BODY, fontSize=9, leading=12, alignment=0, spaceAfter=0)
CELLB = ParagraphStyle("CellB", parent=CELL, fontName="Helvetica-Bold", textColor=colors.white)
BUL = ParagraphStyle("Bul", parent=BODY, leftIndent=14, bulletIndent=2, spaceAfter=4)
TOCP = ParagraphStyle("TOC", parent=BODY, fontSize=10.5, leading=17, alignment=0, spaceAfter=0)


# ---------------------------------------------------------------- flowables
class Placeholder(Flowable):
    def __init__(self, label, width=15.5 * cm, height=5 * cm):
        super().__init__()
        self.label, self.width, self.height = label, width, height

    def wrap(self, aw, ah):
        return self.width, self.height

    def draw(self):
        c = self.canv
        c.setStrokeColor(colors.HexColor("#999999"))
        c.setDash(4, 3)
        c.setFillColor(colors.HexColor("#FAFAFA"))
        c.rect(0, 0, self.width, self.height, fill=1, stroke=1)
        c.setFillColor(GREY)
        c.setFont("Helvetica", 10)
        c.drawCentredString(self.width / 2, self.height / 2 + 4, "Screenshot goes here")
        c.setFont("Helvetica-Oblique", 9)
        c.drawCentredString(self.width / 2, self.height / 2 - 10, self.label)


def find_image(filename):
    """Find an image in IMAGE_DIR ignoring capital letters, so Visualization_01.png also matches."""
    if not os.path.isdir(IMAGE_DIR):
        return None
    wanted = filename.lower()
    for name in os.listdir(IMAGE_DIR):
        if name.lower() == wanted:
            return os.path.join(IMAGE_DIR, name)
    return None


def compressed(path, max_px=1400, quality=82):
    """Shrink a screenshot so the PDF stays small enough for GitHub to preview."""
    img = PILImage.open(path)
    if img.mode in ("RGBA", "LA", "P"):
        background = PILImage.new("RGB", img.size, "white")
        rgba = img.convert("RGBA")
        background.paste(rgba, mask=rgba.split()[-1])
        img = background
    else:
        img = img.convert("RGB")
    if img.width > max_px:
        img = img.resize((max_px, round(img.height * max_px / img.width)), PILImage.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=quality, optimize=True)
    buf.seek(0)
    return buf, img.width, img.height


def shot(filename, caption, max_w=15.5 * cm, max_h=10 * cm, ph_h=5 * cm):
    path = find_image(filename)
    if path:
        buf, iw, ih = compressed(path)
        scale = min(max_w / iw, max_h / ih)
        w, h = iw * scale, ih * scale
        item = Image(buf, width=w, height=h)
    else:
        item = Placeholder(filename, max_w, ph_h)
    return KeepTogether([item, Spacer(1, 3), Paragraph(caption, CAP)])


def P(text, style=BODY):
    return Paragraph(text, style)


def bullets(items):
    return [Paragraph(t, BUL, bulletText="-") for t in items]


def table(data, widths, header=True):
    rows = []
    for i, r in enumerate(data):
        rows.append([Paragraph(str(c), CELLB if (header and i == 0) else CELL) for c in r])
    t = Table(rows, colWidths=widths, repeatRows=1 if header else 0)
    style = [("VALIGN", (0, 0), (-1, -1), "TOP"),
             ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#BBBBBB")),
             ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]
    if header:
        style.append(("BACKGROUND", (0, 0), (-1, 0), NAVY))
        for i in range(1, len(rows)):
            if i % 2 == 0:
                style.append(("BACKGROUND", (0, i), (-1, i), LIGHT))
    t.setStyle(TableStyle(style))
    return [t, Spacer(1, 8)]


# ---------------------------------------------------------------- page art
def title_page(canvas, doc):
    w, h = A4
    canvas.saveState()
    canvas.setFillColor(NAVY)
    canvas.rect(0, h - 9 * cm, w, 9 * cm, fill=1, stroke=0)
    canvas.setFillColor(colors.white)
    canvas.setFont("Helvetica-Bold", 30)
    canvas.drawCentredString(w / 2, h - 4.2 * cm, "Devixo Solutions")
    canvas.setFont("Helvetica", 16)
    canvas.drawCentredString(w / 2, h - 5.6 * cm, "AI/ML Internship Program")
    canvas.setFont("Helvetica-Bold", 14)
    canvas.drawCentredString(w / 2, h - 7.4 * cm, "Task 01")
    canvas.restoreState()


def body_page(canvas, doc):
    w, h = A4
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor("#CCCCCC"))
    canvas.line(2.2 * cm, 1.7 * cm, w - 2.2 * cm, 1.7 * cm)
    canvas.setFont("Helvetica", 8.5)
    canvas.setFillColor(GREY)
    canvas.drawString(2.2 * cm, 1.2 * cm, f"Task 01 | Data Analysis and Visualization | {STUDENT}")
    canvas.drawRightString(w - 2.2 * cm, 1.2 * cm, f"Page {doc.page}")
    canvas.restoreState()


class Doc(BaseDocTemplate):
    def afterFlowable(self, fl):
        if isinstance(fl, Paragraph) and fl.style.name == "H1":
            self.notify("TOCEntry", (0, fl.getPlainText(), self.page))


# ------------------------------------------------------------------ content
def build():
    doc = Doc(OUT_FILE, pagesize=A4, leftMargin=2.2 * cm, rightMargin=2.2 * cm,
              topMargin=2.0 * cm, bottomMargin=2.4 * cm,
              title="Task 01 Report: Data Analysis and Visualization",
              author=STUDENT, subject="Devixo Solutions AI/ML Internship, Task 01")
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="f")
    doc.addPageTemplates([
        PageTemplate(id="title", frames=[frame], onPage=title_page),
        PageTemplate(id="body", frames=[frame], onPage=body_page),
    ])

    s = []

    # ---- title page
    s += [Spacer(1, 7.2 * cm),
          P("<font size=22 color='#1F3A5F'><b>Python Programming, Data Analysis<br/>and Visualization</b></font>",
            ParagraphStyle("t", parent=BODY, alignment=TA_CENTER, leading=28)),
          Spacer(1, 0.4 * cm),
          P("<font size=13 color='#666666'>Hotel Booking Demand dataset</font>",
            ParagraphStyle("t2", parent=BODY, alignment=TA_CENTER)),
          Spacer(1, 2.2 * cm)]
    cover = [["Student Name", STUDENT], ["Internship Domain", DOMAIN], ["Submission Date", DATE]]
    ct = Table([[Paragraph(f"<b>{a}</b>", CELL), Paragraph(b, CELL)] for a, b in cover],
               colWidths=[5 * cm, 8 * cm])
    ct.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.4, colors.HexColor("#BBBBBB")),
                            ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 8)]))
    ct.hAlign = "CENTER"
    s += [ct, NextPageTemplate("body"), PageBreak()]

    # ---- contents
    s.append(P("Contents", ParagraphStyle("TOCTitle", parent=H1)))
    toc = TableOfContents()
    toc.levelStyles = [TOCP]
    s += [toc, PageBreak()]

    # 1
    s.append(P("1. Introduction", H1))
    s.append(P("This report documents Task 01 of the Devixo Solutions AI/ML Internship Program. "
               "The task is to take one real dataset from Kaggle and carry out a full analysis: load it, "
               "check its quality, clean it, explore it, calculate statistics, draw charts and write down "
               "what the data shows. I used the Hotel Booking Demand dataset, which records bookings at two "
               "hotels in Portugal. I was most interested in one question: which bookings get cancelled, and "
               "what do they have in common?"))
    # 2
    s.append(P("2. Objective", H1))
    s += bullets([
        "Load and understand a real dataset with Python and Pandas.",
        "Find and fix data quality problems: missing values, duplicates, wrong data types and impossible values.",
        "Describe the data with statistics and find relationships between variables.",
        "Draw at least ten charts, each with an explanation of what it shows.",
        "Write at least ten insights based on the data, and organize the project on GitHub.",
    ])
    # 3-6
    s.append(P("3. Dataset Name", H1))
    s.append(P("Hotel Booking Demand."))
    s.append(P("4. Dataset Source", H1))
    s.append(P("Kaggle, published by Jesse Mostipak: kaggle.com/datasets/jessemostipak/hotel-booking-demand. "
               "The data comes from the paper by Antonio, Almeida and Nunes (2019), "
               "<i>Hotel booking demand datasets</i>, Data in Brief."))
    s.append(P("5. Dataset Description", H1))
    s.append(P("Each row is one booking made at either a city hotel or a resort hotel in Portugal. "
               "A row records when the booking was made, when the guest arrived, how long they stayed, "
               "how many people came, how the booking was made, the deposit type, the price per night and "
               "whether the booking was cancelled. The dataset contains both numerical and categorical "
               "variables and a date column, so it suits statistics, correlation and many chart types."))
    s.append(P("6. Dataset Size", H1))
    s += table([
        ["", "Raw dataset", "Cleaned dataset"],
        ["Rows", "119,390", fill(CLEAN_ROWS)],
        ["Columns", "32", str(CLEAN_COLS)],
        ["Missing values", "4 columns affected", "0"],
        ["Duplicate rows", "Yes", "0"],
    ], [5 * cm, 5 * cm, 5 * cm])
    s.append(P(f"Duplicate rows removed: {fill(DUPLICATES_REMOVED)}. Invalid rows removed: "
               f"{fill(INVALID_ROWS_REMOVED)}. The cleaned dataset has {CLEAN_COLS} columns: the original 32, minus the "
               "dropped company column, plus four helper columns I added (see section 10)."))

    # 7
    s.append(P("7. Features and Columns Description", H1))
    cols = [
        ["Column", "Type", "Meaning"],
        ["hotel", "Categorical", "City Hotel or Resort Hotel"],
        ["is_cancelled", "Binary", "1 if the booking was cancelled, 0 if not"],
        ["lead_time", "Numerical", "Days between booking and arrival"],
        ["arrival_year, arrival_month, arrival_week, arrival_day", "Numerical / categorical", "Arrival date, split into parts"],
        ["weekend_nights, week_nights", "Numerical", "Nights stayed on weekends and weekdays"],
        ["adults, children, babies", "Numerical", "Number of guests of each kind"],
        ["meal", "Categorical", "Meal package booked"],
        ["country", "Categorical", "Guest's country (code)"],
        ["market_segment, distribution_channel", "Categorical", "How the booking was made"],
        ["is_repeated_guest", "Binary", "1 if the guest has stayed before"],
        ["previous_cancellations", "Numerical", "Earlier cancelled bookings by the guest"],
        ["booking_changes", "Numerical", "Changes made to the booking"],
        ["deposit_type", "Categorical", "No Deposit, Refundable or Non Refund"],
        ["customer_type", "Categorical", "Transient, Contract, Group or Transient-Party"],
        ["avg_daily_rate", "Numerical", "Average price per night (renamed from adr)"],
        ["parking_spaces, special_requests", "Numerical", "Parking spaces and special requests"],
        ["total_guests, total_nights", "Numerical", "Added by me: guests and nights per booking"],
        ["arrival_date", "Date", "Added by me: full arrival date"],
    ]
    s += table(cols, [6.2 * cm, 3.3 * cm, 6.5 * cm])

    # 8
    s.append(P("8. Methodology", H1))
    s.append(P("I worked in Google Colab with Python 3, Pandas, NumPy, Matplotlib and Seaborn. "
               "The work followed the order given in the task:"))
    s += bullets([
        "Loaded the CSV into a DataFrame and inspected its structure, types and missing values.",
        "Cleaned a copy of the data and kept the original so the two could be compared.",
        "Calculated descriptive statistics, found outliers with the IQR rule and built a correlation matrix.",
        "Compared cancellation rates and prices across groups to look for patterns.",
        "Drew ten charts and saved each one as an image.",
        "Wrote the insights and the conclusion, and built a Streamlit dashboard as the bonus task.",
    ])

    # 9
    s.append(P("9. Data Loading", H1))
    s.append(P("The file hotel_bookings.csv was read with pd.read_csv. I then displayed the first five rows, "
               "the last five rows and a random sample of five rows, followed by the shape, the column names, "
               "the data types and the number of missing values. The raw data has 119,390 rows and 32 columns. "
               "I split the columns into numerical, categorical and date columns, because that decides which "
               "statistics and charts make sense. For example, a mean is meaningful for avg_daily_rate but not "
               "for hotel. Screenshots of the code and output are in sections 14 and 15."))

    # 10
    s.append(P("10. Data Cleaning", H1))
    s.append(P("The raw data had missing values, many duplicate rows, a date stored as text and a few "
               "impossible entries. These are the decisions I made and why."))
    s += table([
        ["Problem", "What I did", "Reason"],
        ["company was about 94% missing", "Dropped the column", "Filling that much would be inventing data"],
        ["agent was about 14% missing", "Filled with 0", "A missing agent means the booking had no agent"],
        ["children had 4 missing values", "Filled with 0", "0 is the most common value"],
        ["country had about 0.4% missing", "Filled with Unknown", "Guessing a country would be wrong"],
        ["Duplicate rows", "Removed them", "There is no booking ID, so rows identical in every column were treated as repeats"],
        ["reservation_status_date stored as text", "Converted to datetime", "Needed for date handling"],
        ["Categories stored as text or numbers", "Converted to the category type; agent treated as an ID", "Correct types for grouping and charts"],
        ["Unclear column names such as adr", "Renamed, e.g. avg_daily_rate", "Easier to read"],
        ["Bookings with zero guests", "Removed", "Nobody stayed"],
        ["Negative or extreme room rates", "Removed (kept 0 to 5000)", "Not possible or clear data-entry errors"],
        ["Stays with zero nights", "Removed", "Cannot be used for stay-length or price analysis"],
        ["Meal, segment or channel marked Undefined", "Merged into SC for meal; removed the rest", "Undefined meal means no meal package; the others were very few rows"],
    ], [5.2 * cm, 4.6 * cm, 6.2 * cm])
    s.append(P("I added four helper columns: arrival_month_num, arrival_date, total_guests and total_nights. "
               "Zero-price stays were kept because they are probably complimentary bookings. "
               f"After cleaning there are {fill(CLEAN_ROWS)} rows and {CLEAN_COLS} columns, with no missing "
               "values and no duplicates."))

    # 11
    s.append(P("11. Exploratory Data Analysis", H1))
    s.append(P("I looked at which categories are most common, what the highest and lowest values are, whether "
               "there are outliers and which variables move together. The City Hotel makes up 61.2% of the "
               "bookings and the Resort Hotel 38.8%. Portugal is the most common guest country (31.0%), "
               "followed by Great Britain (12.0%) and France (10.2%). Online travel agent bookings are the "
               "largest market segment, with 51,281 bookings. The average stay is 3.7 nights and the median "
               "is 3. Overall, 27.7% of bookings are cancelled."))

    # 12
    s.append(P("12. Statistical Analysis", H1))
    s.append(P("I calculated the mean, median, mode, minimum, maximum, range, standard deviation and "
               "variance for the numerical columns. The full table is in section 15. The results that "
               "matter most are these:"))
    s += table([
        ["Measure", "Result", "What it tells us"],
        ["Lead time, mean and median", "80 and 50 days", "The mean is well above the median, so a minority of very early bookings pulls the average up. The median is the better description of a typical booking."],
        ["Lead time outliers (IQR rule)", "2.7% above 297 days", "A small group of guests books many months ahead. I kept them, because they are real bookings."],
        ["Length of stay, mean and median", "3.7 and 3 nights", "Most stays are short."],
        ["Average daily rate by hotel", "City 111.66, Resort 100.13", "The city hotel is more expensive on average."],
        ["Strongest correlation", "avg_daily_rate and total_guests, r = 0.41", "A moderate positive link: bookings with more guests tend to have a higher rate."],
        ["Correlation with cancellation", "Strongest is parking_spaces, r = -0.19", "No numerical variable explains cancellation well. Bookings with a parking space tend to be cancelled less."],
    ], [4.4 * cm, 4.2 * cm, 7.4 * cm])
    s.append(P("The standard deviation shows how spread out the values are around the mean. Because the columns "
               "use different units, I also used the coefficient of variation (standard deviation divided by "
               "the mean) to compare how variable each column is. A correlation near 0 means no linear "
               "relationship, and a correlation only shows that two variables move together, not that one "
               "causes the other."))

    # 13
    s.append(P("13. Data Visualizations", H1))
    s.append(P("Ten charts were created, each with a title, labeled axes and a readable size. Each chart is "
               "shown in section 16. This table explains what each one shows."))
    s += table([
        ["Chart", "What it shows and what I found"],
        ["1. Histogram, lead time", "How far ahead guests book. The shape is skewed to the right: most bookings are made within a couple of months, with a long tail of very early bookings. The mean (80 days) is above the median (50 days) because of that tail."],
        ["2. Bar chart, deposit type", "Cancellation rate for each deposit type. Non Refund is 94.7%, far above No Deposit (26.9%) and Refundable (24.3%). This is the most surprising result, because a non-refundable booking would be expected to be cancelled less."],
        ["3. Pie chart, market segment", "Share of bookings by how they were made. Online TA is the largest segment (51,281 bookings), so the hotels depend heavily on online travel agents."],
        ["4. Scatter plot, lead time and rate", "Each point is a booking, colored by cancelled or kept. The strongest correlation among the numerical variables I tested is only 0.41, so lead time and room rate have at most a weak relationship."],
        ["5. Line chart, rate by month", "Seasonal pricing. Rates are highest in August (151.75) and lowest in January (70.88), a gap of 80.87."],
        ["6. Box plot, rate by hotel", "The spread of room rates for each hotel. The city hotel's average is 111.66 and the resort's is 100.13."],
        ["7. Correlation heatmap", "How the numerical variables relate. No pair shows a strong link. The strongest is avg_daily_rate and total_guests (0.41), and the strongest with cancellation is parking_spaces (-0.19)."],
        ["8. Count plot, bookings by month", "Demand by month. August is the busiest (11,190 bookings) and January the quietest (4,638)."],
        ["9. Pair plot", "Every pair of the main variables at once. Lead time is clearly skewed, and no pair shows a strong straight-line pattern, which agrees with the heatmap."],
        ["10. Violin plot, rate by customer type", "The full spread of room rates for each customer type. A wider shape means more bookings at that price, and a longer shape means a wider range of prices."],
    ], [4.6 * cm, 11.4 * cm])

    # 14-16
    s.append(PageBreak())
    s.append(P("14. Code Screenshots", H1))
    for f, c in CODE_SHOTS:
        s.append(shot(f, c, ph_h=5 * cm))
    s.append(PageBreak())
    s.append(P("15. Output Screenshots", H1))
    for f, c in OUTPUT_SHOTS:
        s.append(shot(f, c, ph_h=5 * cm))
    s.append(PageBreak())
    s.append(P("16. Graph Screenshots", H1))
    for f, c in GRAPH_SHOTS:
        s.append(shot(f, c, max_h=9.5 * cm, ph_h=7.5 * cm))
    s.append(P("Bonus: Streamlit dashboard", H2))
    s.append(P("The dashboard (app/app.py in the repository) has filters for hotel, year, market segment, "
               "customer type and lead time, summary numbers, interactive charts, a statistics table and a "
               "correlation heatmap. All of them update when a filter changes."))
    for f, c in DASHBOARD_SHOTS:
        s.append(shot(f, c, max_h=8 * cm, ph_h=6 * cm))

    # 17
    s.append(PageBreak())
    s.append(P("17. Major Findings", H1))
    s += bullets([
        "About 27.7% of bookings are cancelled, roughly 3 in every 10.",
        "Non Refund bookings have a cancellation rate of 94.7%, the opposite of what I expected. The group is small (1,037 bookings) and the data does not show the reason.",
        "Cancelled bookings were made earlier: 106 days ahead on average compared with 71 days for kept bookings.",
        "Repeat guests cancel far less than first-time guests (8.2% against 28.4%).",
        "August is the busiest and most expensive month; January is the quietest and cheapest.",
    ])

    # 18
    s.append(P("18. Insights (15)", H1))
    insights = [
        "The City Hotel accounts for 61.2% of bookings and the Resort Hotel for 38.8%.",
        "Overall, 27.7% of bookings are cancelled, about 3 in every 10.",
        "Online TA is the segment with the highest cancellation rate: 35.5% (51,281 bookings).",
        "Complementary bookings have the lowest cancellation rate: 12.2% (682 bookings).",
        "Non Refund deposits are cancelled 94.7% of the time (1,037 bookings), compared with 26.9% for No Deposit and 24.3% for Refundable.",
        "Cancelled bookings were made 106 days ahead on average, kept bookings 71 days ahead.",
        "The City Hotel has the higher average daily rate: 111.66 against 100.13 for the Resort Hotel.",
        "Room rates peak in August (151.75) and are lowest in January (70.88).",
        "August is the busiest arrival month (11,190 bookings) and January the quietest (4,638).",
        "Guests with no special request cancel 33.5% of the time, against 21.8% for guests with at least one. Requests are associated with lower cancellation.",
        "Repeat guests cancel 8.2% of the time, first-time guests 28.4%.",
        "The strongest correlation is between avg_daily_rate and total_guests (r = 0.41). The numerical variable most related to cancellation is parking_spaces (r = -0.19), a weak link.",
        "2.7% of bookings have an unusually long lead time (over 297 days). The median lead time is 50 days and the mean is 80.",
        "Portugal is the top guest country with 31.0% of bookings, then Great Britain (12.0%) and France (10.2%).",
        "The average stay is 3.7 nights and the median is 3.",
    ]
    for i, t in enumerate(insights, 1):
        s.append(Paragraph(t, BUL, bulletText=f"{i}."))

    # 19
    s.append(P("19. Conclusion", H1))
    s.append(P("I analyzed the Hotel Booking Demand dataset, which has 119,390 bookings from a city hotel and a "
               f"resort hotel. I dropped the mostly empty company column, filled the small gaps in agent, "
               f"children and country, removed {fill(DUPLICATES_REMOVED)} duplicate rows and the impossible "
               f"records, fixed the data types and renamed unclear columns. The cleaned dataset has "
               f"{fill(CLEAN_ROWS)} rows and {CLEAN_COLS} columns with no missing values or duplicates. I then "
               "calculated descriptive statistics, checked outliers and correlations, and drew ten charts."))
    s.append(P("The main result is that 27.7% of bookings are cancelled, and cancellation depends much more on "
               "categories than on numbers. Deposit type, market segment and whether the guest has stayed "
               "before separate high and low cancellation groups much better than any numerical variable "
               "does (the strongest correlation with cancellation is only -0.19). Cancelled bookings were made "
               "earlier on average, and demand and prices both peak in August. A hotel could use this to plan "
               "overbooking, review its deposit policy and look more closely at online agent bookings. The "
               "Non Refund result is the one I would investigate next, since it goes against what I expected. "
               "From this task I learned how to carry a dataset from raw file to conclusions, and how to "
               "explain why each cleaning and analysis choice was made."))

    # 20
    s.append(P("20. GitHub Repository Link", H1))
    s.append(P(f"<link href='{REPO}' color='#1F3A5F'>{REPO}</link>"))
    s.append(P(f"Live dashboard: <link href='{LIVE_APP}' color='#1F3A5F'>{LIVE_APP}</link>"))
    s.append(P("The repository contains the dataset, the notebook, the visualization images, this report, the "
               "Streamlit dashboard and a README."))

    doc.multiBuild(s)
    print("Report written to", OUT_FILE)


if __name__ == "__main__":
    build()
