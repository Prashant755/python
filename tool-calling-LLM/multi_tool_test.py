# STEP 1: Import Required Libraries

# os is used to read API keys from environment variables.
import os

# requests is used to connect with the Railway API.
import requests

# load_dotenv is used to read the values from the .env file.
from dotenv import load_dotenv

# tool is used to convert our normal Python functions into LangChain tools.
from langchain.tools import tool

# init_chat_model is used to connect with the LLM.
from langchain.chat_models import init_chat_model

# These messages are used when communicating with the LLM and tools.
from langchain.messages import HumanMessage, ToolMessage


# STEP 2: Load Railway API Key

# First, load the values from the .env file.
load_dotenv()

# Get the Railway API key from the environment.
# We need this key to access Railway API services.
API_KEY = os.getenv("RAILRADAR_API_KEY")


# STEP 3: Create a Common API Function

# We have three different Railway operations.
# Instead of writing the API connection code three times,
# we are creating one common function and reusing it.

def railway_api(endpoint):

    # Connect to the Railway API and send the required endpoint.
    response = requests.get(
        f"https://api.railradar.in/v1{endpoint}",

        # Send our API key so the Railway server can identify our request.
        headers={
            "Authorization": f"Bearer {API_KEY}"
        },

        # Wait up to 20 seconds for the API response.
        timeout=20
    )

    # If something goes wrong with the API request, show the error.
    response.raise_for_status()

    # The API sends data in JSON format.
    # Convert that data into a Python dictionary and return it.
    return response.json()


# STEP 4: Create Three Railway Tools


# TOOL 1: Get Live Train Status

# This function gets the current running information of a train.
# @tool tells LangChain that this function can be used as an LLM tool.
@tool
def get_live_train_status(train_number: str):
    """Get live running status of a train."""

    # Pass the train number to the Railway API.
    # Example: If the train number is 12957, it checks train 12957.
    return railway_api(f"/trains/{train_number}/live")


# TOOL 2: Get Train Schedule

# This function gets the complete schedule of a particular train.
@tool
def get_train_schedule(train_number: str):
    """Get complete schedule of a train."""

    # Send the train number to the API and get its schedule.
    return railway_api(f"/trains/{train_number}")


# TOOL 3: Search Trains Between Stations

# This function searches for trains between two stations.
# It takes two values: source station and destination station.
@tool
def search_trains(source: str, destination: str) -> dict:
    """Search for trains between source and destination stations."""

    # Send both station names to the Railway API.
    # Example: Hyderabad to Bangalore.
    return railway_api(
        f"/trains/search?source={source}&destination={destination}"
    )


# STEP 5: Initialize the LLM

# Now we are connecting our application with the LLM.
llm = init_chat_model(
    "openai/gpt-oss-20b",       # Model we are going to use.
    model_provider="groq",     # Groq is providing this model.
    temperature=0              # Keeps the responses more consistent.
)


# STEP 6: Connect Our Tools with the LLM

# Keep all three tools in one list.
tools = [
    get_live_train_status,
    get_train_schedule,
    search_trains
]

# Now we are giving these tools to the LLM.
# The LLM can understand what each tool does.
# Based on the user's question, it can select the required tool.
llm_with_tools = llm.bind_tools(tools)


# STEP 7: Ask a Question

# Here we are giving a question directly to the LLM.
question = """
Get live status and schedule of train 12957.
Also find trains between Delhi and Panipat.
"""

# Send the question to the LLM.
# The LLM reads the question and decides which tools are needed.
response = llm_with_tools.invoke(question)

print("\nLLM TOOL CALLS:")

# The LLM returns the tool names and the values required by those tools.
# Let's display which tools the LLM has selected.
for call in response.tool_calls:

    print("Tool Name:", call["name"])
    print("Arguments:", call["args"])


# STEP 8: Execute the Tools

# Create an empty list to keep all the results.
tool_results = []

# Now Python checks which tools the LLM has requested.
# It executes each tool one by one.
for call in response.tool_calls:

    # Get the name of the tool selected by the LLM.
    tool_name = call["name"]

    # Get the values required by that tool.
    # Example: {"train_number": "12912"}
    args = call["args"]

    print(f"\nExecuting Tool: {tool_name}")
    print("Arguments:", args)

    # Find that particular tool from our tools list.
    selected_tool = next(
        t for t in tools if t.name == tool_name
    )

    try:

        # Now we are actually calling the Python function.
        # The function connects to the Railway API and gets the data.
        result = selected_tool.invoke(args)

        # Display the data received from the Railway API.
        print("\nAPI RESULT:")
        print(result)

        # Save the result because we need to send it to the LLM later.
        tool_results.append({
            "tool": tool_name,
            "result": result
        })

    except Exception as e:

        # If any tool fails, display the error.
        print(f"Error in {tool_name}: {e}")


# STEP 9: Get the Final Answer from the LLM

# Check whether we received any results from the tools.
if tool_results:

    # Now we are sending the Railway API results to the LLM.
    # The LLM reads this data and explains it in a simple way.
    final = llm.invoke(f"""

    Explain the following railway information in simple English.

    Use clear bullet points.
    Avoid JSON and technical terms.

    Railway API Results:
    {str(tool_results)[:12000]}

    Original Question:
    {question}

    """)

    # Display the final answer in the output.
    print("\nFINAL ANSWER:")
    print(final.content)

else:

    # If the LLM has not requested any tools,
    # simply display the response received from the LLM.
    print("\nLLM RESPONSE:")
    print(response.content)