import mysql.connector
from mysql.connector import Error
import pandas as pd
from datetime import datetime

DB_CONFIG = {
    "host": "35.199.115.174",
    "port": 3306,
    "user": "looqbox-challenge",
    "password": "looq-challenge",
    "use_pure": True,
}

DATABASE = "looqbox-challenge"


def query_to_dataframe(cursor, query, params=None):
    cursor.execute(query, params or ())
    columns = [column[0] for column in cursor.description]
    return pd.DataFrame(cursor.fetchall(), columns=columns)


def connect_to_database():
    conn = mysql.connector.connect(**DB_CONFIG)

    cursor = conn.cursor()
    cursor.execute("SHOW DATABASES")
    available_databases = [str(row[0]) for row in cursor.fetchall()]

    if DATABASE not in available_databases:
        raise PermissionError(
            f"The MySQL user '{DB_CONFIG['user']}' cannot access database "
            f"'{DATABASE}'. Accessible databases: "
            f"{', '.join(sorted(available_databases)) or '(none)'}"
        )

    cursor.execute(f"USE `{DATABASE}`")
    cursor.close()
    return conn


def validate_date_range(date):
    if not isinstance(date, list) or len(date) != 2:
        raise ValueError("date must be a list with two values: ['YYYY-MM-DD', 'YYYY-MM-DD']")

    start_date = datetime.strptime(date[0], "%Y-%m-%d").date()
    end_date = datetime.strptime(date[1], "%Y-%m-%d").date()

    if start_date > end_date:
        raise ValueError("The start date cannot be greater than the end date.")

    return start_date, end_date


def retrieve_data(product_code=None, store_code=None, date=None):
    """
    Retrieve all columns from data_product_sales.

    Parameters:
        product_code: integer, optional
        store_code: integer, optional
        date: list of two ISO date strings, optional
              Example: ['2019-01-01', '2019-01-31']

    Returns:
        pandas.DataFrame
    """
    filters = []
    params = []

    if product_code is not None:
        if not isinstance(product_code, int):
            raise TypeError("product_code must be an integer.")
        filters.append("PRODUCT_CODE = %s")
        params.append(product_code)

    if store_code is not None:
        if not isinstance(store_code, int):
            raise TypeError("store_code must be an integer.")
        filters.append("STORE_CODE = %s")
        params.append(str(store_code))

    if date is not None:
        start_date, end_date = validate_date_range(date)
        filters.append("DATE BETWEEN %s AND %s")
        params.extend([start_date, end_date])

    query = "SELECT * FROM data_product_sales"

    if filters:
        query += " WHERE " + " AND ".join(filters)

    query += " ORDER BY DATE, STORE_CODE, PRODUCT_CODE;"

    conn = None
    cursor = None

    try:
        conn = connect_to_database()
        cursor = conn.cursor()
        return query_to_dataframe(cursor, query, params)
    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None and conn.is_connected():
            conn.close()


if __name__ == "__main__":
    my_data = retrieve_data(18, 1, ["2019-01-01", "2019-01-31"])
    print(my_data)