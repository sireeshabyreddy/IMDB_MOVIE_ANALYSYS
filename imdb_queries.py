from db_connection import *
import pandas as pd
class MovieNotFoundException(Exception):
    pass
def view_latest_movies(df):
    '''df_unique = df[['title', 'year']].drop_duplicates()
    
    # Sort and display
    print(df_unique.sort_values(by='year', ascending=False).head(10))'''
    
    conn = connect_db()
    query = """
        SELECT DISTINCT title, year 
        FROM imdb_shows 
        WHERE year IS NOT NULL 
        ORDER BY year DESC 
        LIMIT 10
    """
    df = pd.read_sql(query, conn)
    print(df)
    conn.close()


def view_top_rated_movies(df=None):
    """Displays the top 10 highest-rated unique titles (by title)."""
    conn = connect_db()
    query = """
        SELECT title, rating
        FROM (
            SELECT title, MAX(rating) as rating
            FROM imdb_shows
            WHERE rating IS NOT NULL
            GROUP BY title
        ) AS unique_titles
        ORDER BY rating DESC
        LIMIT 10
    """
    df = pd.read_sql(query, conn)
    print(df)
    conn.close()


def search_by_director(df):
    name = input("Enter director name (or actor name): ")
    conn = connect_db()
    query = """
        SELECT title, year, rating 
        FROM imdb_shows 
        WHERE stars LIKE %s
        ORDER BY rating DESC
    """
    try:
        df = pd.read_sql(query, conn, params=(f"%{name}%",))
    finally:
        conn.close()

    if df.empty:
        raise MovieNotFoundException("No movies found for that director or actor.")

    # Drop duplicates by title (keep first highest-rated one)
    df = df.drop_duplicates(subset='title', keep='first')

    print("\nUnique movies found:\n")
    print(df[['title', 'year', 'rating']].to_string(index=False))

def filter_by_genre(df):
    '''genre = input("Enter genre (e.g., Action, Comedy): ")
    filtered = df[df['genre'].str.contains(genre, case=False, na=False)]
    print(filtered[['title', 'genre', 'rating']].head(10))'''
    genre = input("Enter genre (e.g., Action, Comedy): ")
    conn = connect_db()
    query = """
        SELECT title, genre, rating 
        FROM imdb_shows 
        WHERE genre LIKE %s 
        LIMIT 10
    """
    df = pd.read_sql(query, conn, params=(f"%{genre}%",))
    print(df)
    conn.close()

def movies_by_certificate(df):
    """cert = input("Enter certificate (e.g., PG, R, U): ")
    filtered = df[df['certificate'].str.upper() == cert.upper()]
    print(filtered[['title', 'certificate', 'rating']].head(10))"""
    cert = input("Enter certificate (e.g., PG, R, U): ")
    conn = connect_db()
    query = """
        SELECT title, certificate, rating 
        FROM imdb_shows 
        WHERE UPPER(certificate) = %s 
        LIMIT 10
    """
    df = pd.read_sql(query, conn, params=(cert.upper(),))
    print(df)
    conn.close()

def movies_with_most_votes(df):

    """df_unique = df.sort_values(by='votes', ascending=False).drop_duplicates(subset='title', keep='first')
    top_movies = df_unique[['title', 'votes']].head(10)
    print(top_movies)"""
    
    conn = connect_db()
    query = """
    SELECT title, MAX(votes) AS votes
    FROM imdb_shows
    WHERE votes IS NOT NULL
    GROUP BY title
    ORDER BY votes DESC
    LIMIT 10
"""
    df = pd.read_sql(query, conn)
    print(df)
    conn.close()


def average_rating_per_genre(df):
    """df['genre'] = df['genre'].fillna('Unknown')
    df_genre = df.groupby('genre')['rating'].mean().sort_values(ascending=False).head(10)
    print(df_genre)"""
    conn = connect_db()
    query = """
        SELECT genre, AVG(rating) AS avg_rating 
        FROM imdb_shows 
        WHERE genre IS NOT NULL 
        GROUP BY genre 
        ORDER BY avg_rating DESC 
        LIMIT 10
    """
    df = pd.read_sql(query, conn)
    print(df)
    conn.close()
