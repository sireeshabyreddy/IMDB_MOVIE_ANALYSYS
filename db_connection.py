import mysql.connector
# MySQL Connection
def connect_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Siri@649",
        database="IMDB",
        port=3307
    )
