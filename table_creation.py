import logging

class IMDBException(Exception):
    pass
# Setup logging
logging.basicConfig(filename="imdb_analysis.log", level=logging.INFO,
                    format='%(asctime)s - %(levelname)s - %(message)s')

# === Connect to MySQL and create table ===
from db_connection import *
def store_to_mysql(df):
    try:
        conn = mysql.connector.connect(
            host="localhost", port=3307,
            user="root", password="Siri@649",
            database="IMDB"
        )
        cursor = conn.cursor()

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS imdb_shows (
        id INT AUTO_INCREMENT PRIMARY KEY,
        title VARCHAR(255) NOT NULL,
        year YEAR,
        certificate VARCHAR(20),
        duration VARCHAR(20),
        genre VARCHAR(100),
        rating FLOAT CHECK (rating BETWEEN 0 AND 10),
        description TEXT,
        stars TEXT,
        votes INT DEFAULT 0 CHECK (votes >= 0),
        UNIQUE (title, year)
    )
        """)

        insert_query = """
        INSERT INTO imdb_shows
        (title, year, certificate, duration, genre, rating, description, stars, votes)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """

        for _, row in df.iterrows():
            try:
               cursor.execute(insert_query, tuple(row))
            except mysql.connector.IntegrityError as dup_err:
                logging.warning(f"Duplicate entry skipped: {row['title']} ({row['year']})")


        conn.commit()
        cursor.close()
        conn.close()

        logging.info("Data stored to MySQL successfully")
    except Exception as e:
        logging.error(f"MySQL Error: {str(e)}")
        raise IMDBException("MySQL Insertion Failed")

