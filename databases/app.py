
# import pymysql

# # pymysql = Third-party library

# # MySQL Connection
# def get_db_connection():
#     return pymysql.connect(
#         host="127.0.0.1",
#         user="root",
#         password="Singh@123",
#         database="emp_dept",
#         port=3306
#     )


# # Retrieve all employees
# def get_employees():

#     conn = get_db_connection()

#     try:
#         cursor = conn.cursor()

#         cursor.execute("SELECT * FROM emp")

#         employees = cursor.fetchall()

#         return employees

#     finally:
#         cursor.close()
#         conn.close()


# # Calling the function
# result = get_employees()

# print("All Employee Records:")

# for employee in result:
#     print(employee)


import pymysql

# pymysql = Third-party library

# MySQL Connection
def get_db_connection():
    return pymysql.connect(
        host="127.0.0.1",
        user="root",
        password="Singh@123",
        database="emp_dept",
        port=3306
    )


# Retrieve all departments
def get_departments():

    conn = get_db_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM dept")

        departments = cursor.fetchall()

        return departments

    finally:
        cursor.close()
        conn.close()


# Calling the function
result = get_departments()

print("All Department Records:")

for department in result:
    print(department)