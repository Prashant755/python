
import pymysql

# MySQL Connection
def get_db_connection():
    return pymysql.connect(
        host="127.0.0.1",
        user="root",
        password="Singh@123",
        database="student_db",
        port=3306
    )

# Test database connection
try:
    connection = get_db_connection()

    print("Successfully connected to MySQL!")

    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT DATABASE(), VERSION(), CURRENT_USER()
        """)

        result = cursor.fetchone()

        print("Database:", result[0])
        print("MySQL Version:", result[1])
        print("Connected User:", result[2])

    connection.close()
    print("Database connection closed successfully.")

except pymysql.MySQLError as e:
    print("MySQL connection failed:", e)
