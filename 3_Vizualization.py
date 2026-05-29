import matplotlib.pyplot as plt
import mysql.connector
import pandas as pd

DB_CONFIG = {
    "host": "35.199.115.174",
    "port": 3306,
    "user": "looqbox-challenge",
    "password": "looq-challenge",
    "database": "looqbox-challenge",
    "use_pure": True,
}

OUTPUT_FILE = "case_3_imdb_genre_revenue_rating.png"


def query_to_dataframe(cursor, query):
    cursor.execute(query)
    columns = [column[0] for column in cursor.description]
    return pd.DataFrame(cursor.fetchall(), columns=columns)


def load_imdb_movies():
    query = """
SELECT
      Title,
      Genre,
      Year,
      Runtime,
      Rating,
      Votes,
      RevenueMillions,
      Metascore
FROM IMDB_movies
"""

    conn = None
    cursor = None

    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        return query_to_dataframe(cursor, query)
    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None and conn.is_connected():
            conn.close()


def prepare_genre_summary(movies):
    movies = movies.copy()
    movies["Rating"] = pd.to_numeric(movies["Rating"])
    movies["RevenueMillions"] = pd.to_numeric(movies["RevenueMillions"])
    movies["Votes"] = pd.to_numeric(movies["Votes"])

    movies = movies.dropna(subset=["Genre", "Rating", "RevenueMillions", "Votes"])
    movies["Genre"] = movies["Genre"].str.split(",")

    genre_movies = movies.explode("Genre")
    genre_movies["Genre"] = genre_movies["Genre"].str.strip()

    return (
        genre_movies.groupby("Genre", as_index=False)
        .agg(
            MOVIES=("Title", "count"),
            AVG_RATING=("Rating", "mean"),
            TOTAL_REVENUE_MILLIONS=("RevenueMillions", "sum"),
            TOTAL_VOTES=("Votes", "sum"),
        )
        .query("MOVIES >= 10")
        .sort_values("TOTAL_REVENUE_MILLIONS", ascending=False)
        .head(10)
    )


def create_imdb_visualization(genre_summary):
    chart_data = genre_summary.sort_values("TOTAL_REVENUE_MILLIONS")

    fig, ax = plt.subplots(figsize=(12, 7))
    bars = ax.barh(
        chart_data["Genre"],
        chart_data["TOTAL_REVENUE_MILLIONS"],
        color="#2f6f8f",
    )

    ax.set_title("Top IMDb Genres by Total Revenue")
    ax.set_xlabel("Total Revenue (US$ Millions)")
    ax.set_ylabel("Genre")
    ax.grid(axis="x", alpha=0.3)

    for bar, rating in zip(bars, chart_data["AVG_RATING"]):
        ax.text(
            bar.get_width(),
            bar.get_y() + bar.get_height() / 2,
            f"  Rating {rating:.1f}",
            va="center",
        )

    fig.tight_layout()
    fig.savefig(OUTPUT_FILE, dpi=150)
    plt.close(fig)


def explain_visualization():
    return (
        "I chose a horizontal bar chart because it is a clear way to compare "
        "movie genres. Total revenue shows the financial performance of each "
        "genre, and the average rating adds information about quality. Because "
        "movies can have multiple genres, the Genre column was split before "
        "the data was grouped and analyzed."
    )

if __name__ == "__main__":
    imdb_movies = load_imdb_movies()
    summary = prepare_genre_summary(imdb_movies)
    create_imdb_visualization(summary)

    print("IMDb genre visualization data")
    print(summary)
    print(f"\nVisualization saved as: {OUTPUT_FILE}")
    print("\nWhy this visualization:")
    print(explain_visualization())
