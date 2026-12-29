APL LOGISTICS - CUSTOMER, PRODUCT AND PROFITABILITY DASHBOARD
=============================================================

A Streamlit dashboard showing which customers, products and markets make
profit, which lose it, and how discounts relate to margin.


1. PROJECT FILES
----------------
app.py                      Dashboard entry point
requirements.txt            Python packages (streamlit, pandas, plotly)
src/data_loader.py          Loads and cleans the data
src/metrics.py              Summary and what-if calculations
data/raw/APL_Logistics_Raw.csv
                            Source dataset

The source file name and path are set in src/data_loader.py
(SOURCE_FILE). Check that they match your copy.


2. SETUP
--------
You need Python (3.10 or newer recommended). Open a terminal in the
project folder.

  python -m venv .venv

Activate the environment:
  Windows:      .venv\Scripts\activate
  macOS/Linux:  source .venv/bin/activate

Install and run:
  pip install -r requirements.txt
  streamlit run app.py

The dashboard opens in the browser, usually at http://localhost:8501


3. DATASET
----------
180,519 rows and 40 columns. One row is one order line item.
The file is Latin-1 encoded, not UTF-8.

Markets:    LATAM, Europe, Pacific Asia, USCA, Africa
Segments:   Consumer, Corporate, Home Office

Missing values: Customer Lname (8 rows), Customer Zipcode (3 rows).
No fully duplicated rows.


4. DASHBOARD
------------
Sidebar filters: customer segment, market, category, order region,
product, discount rate range (0-25%), and an option to exclude
cancelled / suspected-fraud lines (off by default).

Headline figures: sales before discount, net revenue, profit, margin %
and share of losing lines.

Tabs:
  Revenue & Profit     Profit by market and segment, margin by segment
                       and region, loss severity
  Customer Value       Top and bottom 10 customers by profit
  Product & Category   Sales vs margin, margin by category, category x
                       market heatmap, lowest-margin products
  Discount Impact      Margin and losing lines by discount band, plus a
                       discount cap what-if
  Tableau              Preview charts, or an embedded Tableau Public view


5. DEFINITIONS
--------------
Margin %       Profit divided by net revenue (after discount)
Losing lines   Share of order lines flagged as a loss
Customers      Grouped by customer id, because names are not unique


6. TABLEAU (OPTIONAL)
---------------------
After publishing to Tableau Public, paste the link into TABLEAU_URL near
the top of app.py. The embedded view needs an internet connection.


7. LIMITATIONS
--------------
- No order date, so there are no trends over time.
- No Order Id, so results cannot be grouped by order.
- No shipping cost column, so its effect on margin is not measured.
- The what-if assumes the same quantity sold at a lower discount and
  unchanged costs. Treat it as an upper limit, not a forecast.
- Discount and margin patterns are associations, not proof of cause.
- Cancelled and suspected-fraud lines are included unless you tick the
  exclude box.


8. DATA PRIVACY
---------------
The dataset contains customer names and addresses, and the Customer
Value tab displays names. Do not publish the raw data or a public copy of
the dashboard without permission.

