import mysql.connector

def get_db_connection():
    return mysql.connector.connect(
        host="127.0.0.1",
        user="root", # change if needed
        password="Sheila@123",
        database="mydaktari_db"
    )
