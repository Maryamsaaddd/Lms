import mysql.connector

def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="MySQLPassword15",
        database="lms_db",
        port=3306
    )