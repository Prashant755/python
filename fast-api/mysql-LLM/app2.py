
import pymysql
from groq import Groq
from dotenv import load_dotenv
import os
import re

# ==========================================
# Step 1: Load environment variables
# ==========================================

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY is missing from .env file")

# Initialize Groq client
client = Groq(api_key=api_key)


# ==========================================
# Step 2: MySQL Connection
# ==========================================

def get_db_connection():
    return pymysql.connect(
        host="127.0.0.1",
        user="root",
        password=os.getenv("MYSQL_PASSWORD"),
        database="student_db",
        port=3306,
        cursorclass=pymysql.cursors.DictCursor
    )


# ==========================================
# Step 3: Fetch Database Information
# ==========================================

try:

    connection = get_db_connection()

    print("Successfully connected to MySQL!")

    with connection.cursor() as cursor:

        cursor.execute("SELECT * FROM students")
        students = cursor.fetchall()

        cursor.execute("SELECT * FROM users")
        users = cursor.fetchall()

        cursor.execute("DESCRIBE students")
        schema = cursor.fetchall()

    connection.close()

    print("\nDatabase records fetched successfully!")

    # ==========================================
    # Step 4: Prepare Database Information
    # ==========================================

    data = f"""
    Students Table Structure:
    {schema}

    Students Records:
    {students}

    Users Records:
    {users}
    """

    question = """
    Update the course to Suchdava-Science
    for Maanit Singh and Lipika Singh.
    """

    # ==========================================
    # Step 5: Generate SQL using Groq
    # ==========================================

    chat_completion = client.chat.completions.create(
        messages=[
            {
                "role": "system",
                "content": """
                You are a MySQL expert.

                Generate exactly one valid MySQL UPDATE statement.

                Only update the students table.

                Do not generate DELETE, DROP, INSERT,
                ALTER, TRUNCATE or other statements.

                Always include a WHERE condition.

                Do not execute SQL.

                Return only SQL without markdown.
                """
            },
            {
                "role": "user",
                "content": f"""
                Database Information:
                {data}

                Question:
                {question}
                """
            }
        ],
        model="openai/gpt-oss-120b"
    )

    # ==========================================
    # Step 6: Extract Generated SQL
    # ==========================================

    sql_query = chat_completion.choices[0].message.content.strip()

    # Remove markdown code fences
    sql_query = re.sub(
        r"^```(?:sql)?\s*",
        "",
        sql_query,
        flags=re.I
    )

    sql_query = re.sub(r"\s*```$", "", sql_query).strip()

    print("\n========== GENERATED SQL ==========")
    print(sql_query)

    # ==========================================
    # Step 7: Validate Generated SQL
    # ==========================================

    normalized_sql = sql_query.strip()

    # Allow only one UPDATE statement on students
    if not re.fullmatch(
        r"UPDATE\s+students\s+SET\s+course\s*=\s*"
        r"'Suchdava-Science'\s+WHERE\s+"
        r"name\s+IN\s*\(\s*"
        r"'Maanit Singh'\s*,\s*'Lipika Singh'"
        r"\s*\)\s*;?",
        normalized_sql,
        flags=re.I
    ):
        raise ValueError(
            "Unexpected or unsafe SQL generated. Execution cancelled."
        )

    # ==========================================
    # Step 8: Ask User Approval
    # ==========================================

    approval = input(
        "\nDo you want to execute this update? (yes/no): "
    )

    if approval.lower().strip() != "yes":

        print("\nUpdate cancelled by user.")

    else:

        # ==========================================
        # Step 9: Connect Again to MySQL
        # ==========================================

        connection = get_db_connection()

        try:

            with connection.cursor() as cursor:

                # Check existing student records
                cursor.execute(
                    """
                    SELECT id, name, course
                    FROM students
                    WHERE name IN (%s, %s)
                      AND course = %s
                    FOR UPDATE
                    """,
                    (
                        "Maanit Singh",
                        "Lipika Singh",
                        "Suchdava"
                    )
                )

                selected_students = cursor.fetchall()

                print("\nStudents selected for update:")

                for student in selected_students:
                    print(student)

                # Ensure exactly two records exist
                if len(selected_students) != 2:
                    raise ValueError(
                        "Expected exactly 2 students. "
                        "Update cancelled."
                    )

                # ==========================================
                # Step 10: Execute Parameterized UPDATE
                # ==========================================

                cursor.execute(
                    """
                    UPDATE students
                    SET course = %s
                    WHERE name IN (%s, %s)
                      AND course = %s
                    """,
                    (
                        "Suchdava-Science",
                        "Maanit Singh",
                        "Lipika Singh",
                        "Suchdava"
                    )
                )

                affected_rows = cursor.rowcount

                if affected_rows != 2:
                    raise ValueError(
                        f"Expected 2 updated rows, got {affected_rows}"
                    )

            # ==========================================
            # Step 11: Commit Transaction
            # ==========================================

            connection.commit()

            print("\nUpdate successful!")
            print("Rows affected:", affected_rows)

            # ==========================================
            # Step 12: Verify Updated Records
            # ==========================================

            with connection.cursor() as cursor:

                cursor.execute(
                    """
                    SELECT id, name, course
                    FROM students
                    WHERE name IN (%s, %s)
                    """,
                    (
                        "Maanit Singh",
                        "Lipika Singh"
                    )
                )

                updated_students = cursor.fetchall()

                print("\n========== UPDATED RECORDS ==========")

                for student in updated_students:
                    print(student)

        except Exception as e:

            connection.rollback()

            print("\nUpdate failed:", e)

        finally:

            connection.close()

except Exception as e:

    print("\nApplication error:", type(e).__name__, e)
