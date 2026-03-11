import mysql.connector

db = mysql.connector.connect(
host="localhost",
user="root",
password="Akhil10052006",
database="course_platform"
)

cursor = db.cursor()