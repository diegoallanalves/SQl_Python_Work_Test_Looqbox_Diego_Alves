from datetime import datetime

import matplotlib.pyplot as plt
import mysql.connector
import pandas as pd
from mysql.connector import Error


DB_CONFIG = {
    "host": "35.199.115.174",
    "port": 3306,
    "user": "looqbox-challenge",
    "password": "looq-challenge",
    "database": "looqbox-challenge",
    "use_pure": True,
}

FILTER_PERIOD = ["2019-10-01", "2019-12-31"]
OUTPUT_FILE = "case_2_sales_by_business_area_q4_2019.png"

QUERY_1 = """
SELECT
      STORE_CODE,
      STORE_NAME,
      START_DATE,
      END_DATE,
      BUSINESS_NAME,
      BUSINESS_CODE
FROM data_store_cad
"""

QUERY_2 = """
SELECT
        STORE_CODE,
        DATE,
        SALES_VALUE,
        SALES_QTY
FROM data_store_sales
WHERE DATE BETWEEN '2019-01-01' AND '2019-12-31'
"""


def query_to_dataframe(cursor, query):
    cursor.execute(query)
    columns = [column[0] for column in cursor.description]
    return pd.DataFrame(cursor.fetchall(), columns=columns)


def validate_date_range(date_range):
    if not isinstance(date_range, list) or len(date_range) != 2:
        raise ValueError("date_range must be a list like ['YYYY-MM-DD', 'YYYY-MM-DD'].")

    start_date = datetime.strptime(date_range[0], "%Y-%m-%d")
    end_date = datetime.strptime(date_range[1], "%Y-%m-%d")

    if start_date > end_date:
        raise ValueError("The start date cannot be greater than the end date.")

    return start_date, end_date


def load_client_data():
    conn = None
    cursor = None

    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()

        stores = query_to_dataframe(cursor, QUERY_1)
        sales = query_to_dataframe(cursor, QUERY_2)

        return stores, sales
    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None and conn.is_connected():
            conn.close()


def prepare_visualization_data(stores, sales, date_range):
    start_date, end_date = validate_date_range(date_range)

    stores = stores.copy()
    sales = sales.copy()

    stores["STORE_CODE"] = pd.to_numeric(stores["STORE_CODE"])
    sales["STORE_CODE"] = pd.to_numeric(sales["STORE_CODE"])
    sales["DATE"] = pd.to_datetime(sales["DATE"])
    sales["SALES_VALUE"] = pd.to_numeric(sales["SALES_VALUE"])

    filtered_sales = sales[
        (sales["DATE"] >= start_date)
        & (sales["DATE"] <= end_date)
    ].copy()

    sales_with_business = filtered_sales.merge(
        stores[["STORE_CODE", "BUSINESS_NAME"]],
        on="STORE_CODE",
        how="left",
    )

    return (
        sales_with_business.groupby(["DATE", "BUSINESS_NAME"], as_index=False)["SALES_VALUE"]
        .sum()
        .sort_values(["DATE", "BUSINESS_NAME"])
    )


def create_visualization(daily_sales):
    chart_data = daily_sales.pivot(
        index="DATE",
        columns="BUSINESS_NAME",
        values="SALES_VALUE",
    ).fillna(0)

    fig, ax = plt.subplots(figsize=(12, 7))
    chart_data.plot(ax=ax, linewidth=2)

    ax.set_title("Daily Sales by Business Area - Q4 2019")
    ax.set_xlabel("Date")
    ax.set_ylabel("Sales Value ($)")
    ax.grid(True, alpha=0.3)
    ax.legend(title="Business Area")

    fig.tight_layout()
    fig.savefig(OUTPUT_FILE, dpi=150)
    plt.close(fig)


def main():
    stores, sales = load_client_data()
    daily_sales = prepare_visualization_data(stores, sales, FILTER_PERIOD)
    create_visualization(daily_sales)

    print("Visualization data")
    print(daily_sales)
    print(f"\nVisualization saved as: {OUTPUT_FILE}")


if __name__ == "__main__":
    try:
        main()
    except Error as exc:
        print(f"MySQL error {exc.errno}: {exc.msg}")
    except ValueError as exc:
        print(exc)
