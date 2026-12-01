
import pymysql
from groq import Groq
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Initialize Groq client
client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

# MySQL Connection
def get_db_connection():
    return pymysql.connect(
        host="127.0.0.1",
        user="root",
        password=os.getenv("MYSQL_PASSWORD"),
        database="student_db",
        port=3306
    )

try:
    connection = get_db_connection()

    print("Successfully connected to MySQL!")

    with connection.cursor() as cursor:

        # Fetch students
        cursor.execute("SELECT * FROM students")
        students = cursor.fetchall()

        # Fetch users
        cursor.execute("SELECT * FROM users")
        users = cursor.fetchall()

    connection.close()

    # Combine database records
    data = f"""
    Students Records:
    {students}

    Users Records:
    {users}
    """

    print("\nDatabase records fetched successfully!")

    # Ask question
    question = "Update the course to Suchdava-Science for Maanit Singh and Lipika Singh."

    # Send data to Groq LLM
    chat_completion = client.chat.completions.create(

        messages=[
            {
                "role": "system",
                "content": "give response as a helpful assistant."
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

        model="openai/gpt-oss-120b",
    )

    # Print AI response
    print("\n========== AI RESPONSE ==========")

    print(chat_completion.choices[0].message.content)

except pymysql.MySQLError as e:
    print("MySQL error:", e)

except Exception as e:
    print("Application error:", e)
