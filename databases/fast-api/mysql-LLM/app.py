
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

try:
    connection = get_db_connection()

    print("Successfully connected to MySQL!")

    with connection.cursor() as cursor:

        # Fetch all records from students table
        print("\n========== STUDENTS TABLE ==========")

        cursor.execute("SELECT * FROM students")
        students = cursor.fetchall()

        for student in students:
            print(student)

        # Fetch all records from users table
        print("\n========== USERS TABLE ==========")

        cursor.execute("SELECT * FROM users")
        users = cursor.fetchall()
          
        for user in users:
            print(user)

    connection.close()
    print("\nDatabase connection closed successfully.")

except pymysql.MySQLError as e:
    print("MySQL error:", e)
