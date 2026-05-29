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


def query_to_dataframe(cursor, query):
    cursor.execute(query)
    columns = [column[0] for column in cursor.description]
    return pd.DataFrame(cursor.fetchall(), columns=columns)


def run_answers():
    queries = {
        "1. What are the 10 most expensive products in the company?": """
            SELECT
                PRODUCT_COD,
                PRODUCT_NAME,
                PRODUCT_VAL
            FROM data_product
            ORDER BY PRODUCT_VAL DESC, PRODUCT_NAME ASC
            LIMIT 10;
        """,
        "2. What sections do the 'BEBIDAS' and 'PADARIA' departments have?": """
            SELECT DISTINCT
                DEP_NAME,
                SECTION_COD,
                SECTION_NAME
            FROM data_product
            WHERE DEP_NAME IN ('BEBIDAS', 'PADARIA')
            ORDER BY DEP_NAME, SECTION_NAME;
        """,
        "3. What was the total sale of products (in $) of each Business Area in the first quarter of 2019?": """
            SELECT
                sc.BUSINESS_NAME,
                ROUND(SUM(ps.SALES_VALUE), 2) AS TOTAL_SALES_VALUE
            FROM data_product_sales AS ps
            JOIN data_store_cad AS sc
                ON CAST(ps.STORE_CODE AS UNSIGNED) = sc.STORE_CODE
            WHERE ps.DATE >= '2019-01-01'
                AND ps.DATE < '2019-04-01'
            GROUP BY sc.BUSINESS_NAME
            ORDER BY TOTAL_SALES_VALUE DESC;
        """,
    }

    conn = None
    cursor = None

    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()

        for question, query in queries.items():
            print(f"\n{question}")
            print(query_to_dataframe(cursor, query))

    except Error as exc:
        print(f"MySQL error {exc.errno}: {exc.msg}")
    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None and conn.is_connected():
            conn.close()


if __name__ == "__main__":
    run_answers()
