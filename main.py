import os
import re
import logging
import pandas as pd

from db_connection import connect_db
from table_creation import store_to_mysql
from visaulisation import visualize_rating_distribution, visualize_votes_by_year
from imdb_queries import (
    view_latest_movies,
    view_top_rated_movies,
    search_by_director,
    filter_by_genre,
    movies_by_certificate,
    movies_with_most_votes,
    average_rating_per_genre,
    MovieNotFoundException
)


# Read data from MySQL
def read_data():
    try:
        conn = connect_db()
        df = pd.read_sql("SELECT * FROM imdb_shows", conn)
        conn.close()
        return df
    except Exception as e:
        logging.error("Error fetching data: %s", e)
        raise


# Handle missing data
def handle_missing_data(df):
    df = df.dropna(subset=['rating', 'year'])
    df['certificate'] = df['certificate'].fillna('Unrated')
    df['duration'] = df['duration'].fillna('Unknown')
    df['genre'] = df['genre'].fillna('Unknown')
    logging.info("Missing data cleaned.")
    return df


def export_to_csv(df):
    df.to_csv("imdb_export.csv",index=False,compression=None)
    print("Exported to imdb_export.csv")


def export_to_excel(df):
    df.to_excel("imdb_export.xlsx", index=False)
    print("Exported to imdb_export.xlsx")


def show_missing_data(df):
    print("Missing values in each column:\n")
    print(df.isnull().sum())


def data_summary(df):
    print(df.describe(include='all'))


def clean_year_column(year_str):
    match = re.findall(r"\d{4}", str(year_str))
    if match:
        return int(match[0])
    return None


def clean_stars(value):
    if not isinstance(value, str):
        return ''
    cleaned = re.sub(r'\|.*$', '', value)
    cleaned = re.sub(r'(Director[s]?:|Stars?:)', '', cleaned, flags=re.IGNORECASE)
    return cleaned.strip(", ").replace('\n', '').strip()


def load_and_clean_csv(file_path):
    try:
        df = pd.read_csv(file_path, encoding='utf-8', on_bad_lines='skip')
        df = df.dropna(subset=['title', 'rating'])

        df['votes'] = (
            df['votes']
            .astype(str)
            .str.replace(',', '', regex=False)
            .replace('nan', '0')
        )
        df['votes'] = pd.to_numeric(df['votes'], errors='coerce').fillna(0).astype(int)
        df['rating'] = pd.to_numeric(df['rating'], errors='coerce').fillna(0.0).astype(float)

        df['year'] = df['year'].apply(clean_year_column)
        df = df.dropna(subset=['year'])
        df['year'] = df['year'].astype(int)
        df['stars'] = df['stars'].apply(clean_stars)

        text_columns = ['title', 'certificate', 'duration', 'genre', 'description', 'stars']
        df[text_columns] = df[text_columns].astype(str).apply(lambda col: col.str.strip())

        logging.info("CSV loaded and cleaned successfully")
        return df
    except Exception as e:
        logging.error(f"Error loading/cleaning CSV: {str(e)}")
        raise Exception("CSV Loading Failed")


def show_menu():
    print("""
    === IMDB Movie Analysis Menu ===
    1. View Latest Movies
    2. View Top Rated Movies
    3. Search by Director
    4. Filter by Genre
    5. Movies by Certificate
    6. Movies with Most Votes
    7. Average Rating per Genre
    8. Movies by Duration
    9. Export to CSV
    10. Export to Excel
    11. Visualize Ratings Distribution
    12. Visualize Average Votes by Year
    13. Show Rows with Missing Data
    14. Data Summary Report
    15. Exit
    """)


def movies_by_duration():
    conn = connect_db()
    print("\nMovies by Duration:")
    print("1. Longest Movies")
    print("2. Shortest Movies")
    print("3. Grouping Movies by Duration Ranges")

    choice = int(input("Enter your choice (1-3): "))

    if choice == 1:
        query = """
            SELECT title, duration,
                (CASE 
                    WHEN duration LIKE '%h%' THEN
                        COALESCE(SUBSTRING_INDEX(duration, 'h', 1) * 60, 0)
                    ELSE 0
                END) +
                (CASE 
                    WHEN duration LIKE '%min%' THEN
                        COALESCE(
                            TRIM(
                                SUBSTRING_INDEX(
                                    SUBSTRING_INDEX(duration, 'min', 1),
                                    ' ',
                                    -1
                                )
                            ) * 1,
                            0
                        )
                    ELSE 0
                END) AS duration_minutes
            FROM imdb_shows
            WHERE duration IS NOT NULL
            ORDER BY duration_minutes DESC
            LIMIT 10;
        """
        result = pd.read_sql_query(query, conn)
        print(result)

    elif choice == 2:
        query = """
            SELECT title, duration 
            FROM imdb_shows 
            WHERE duration IS NOT NULL 
            ORDER BY duration ASC 
            LIMIT 10;
        """
        result = pd.read_sql_query(query, conn)
        print(result)

    elif choice == 3:
        query = """
            SELECT 
                CASE 
                    WHEN duration < 60 THEN 'Short (<60 min)'
                    WHEN duration BETWEEN 60 AND 90 THEN 'Medium (60-90 min)'
                    WHEN duration BETWEEN 91 AND 120 THEN 'Standard (91-120 min)'
                    WHEN duration > 120 THEN 'Long (>120 min)'
                    ELSE 'Unknown'
                END AS duration_range,
                COUNT(*) AS movie_count
            FROM imdb_shows
            WHERE duration IS NOT NULL
            GROUP BY duration_range;
        """
        result = pd.read_sql_query(query, conn)
        print(result)

    else:
        print("Invalid choice. Please select 1-3.")
    conn.close()


def main():
    try:
        df = read_data()
        df = handle_missing_data(df)

        while True:
            show_menu()
            try:
                choice = int(input("Enter your choice (1-15): "))
                if choice == 1:
                    view_latest_movies(df)
                elif choice == 2:
                    view_top_rated_movies(df)
                elif choice == 3:
                    search_by_director(df)
                elif choice == 4:
                    filter_by_genre(df)
                elif choice == 5:
                    movies_by_certificate(df)
                elif choice == 6:
                    movies_with_most_votes(df)
                elif choice == 7:
                    average_rating_per_genre(df)
                elif choice == 8:
                    movies_by_duration()
                elif choice == 9:
                    export_to_csv(df)
                elif choice == 10:
                    export_to_excel(df)
                elif choice == 11:
                    visualize_rating_distribution(df)
                elif choice == 12:
                    visualize_votes_by_year(df)
                elif choice == 13:
                    show_missing_data(df)
                elif choice == 14:
                    data_summary(df)
                elif choice == 15:
                    print("Thank you! Exiting.")
                    break
                else:
                    print("Invalid choice. Please enter a number between 1 and 15.")
            except MovieNotFoundException as mnfe:
                print(mnfe)
                logging.warning("Director search failed: %s", mnfe)
            except Exception as e:
                print(f"Error: {e}")
                logging.error("Unexpected error: %s", e)

    except Exception as e:
        print("Could not load data. Check your database or configuration.")
        logging.critical("Startup failed: %s", e)


if __name__ == "__main__":
    cleaned_df = load_and_clean_csv("C:\\Users\\Siva Rama Yogi\\Desktop\\IMDB_MOVIE_ANALYSIS\\IMBD.csv")
    store_to_mysql(cleaned_df)
    main()

