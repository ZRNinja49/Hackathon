import os
import json

from dotenv import load_dotenv
from openai import OpenAI

from tools import (
    calculator,
    weather_tool,
    text_tool,
    wikipedia_tool
)

load_dotenv()

client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)


# --------------------------------------------------
# TOOL FUNCTIONS
# --------------------------------------------------

def execute_tool(name, arguments):

    if name == "calculator":
        return calculator(
            arguments["expression"]
        )

    elif name == "weather_tool":
        return weather_tool(
            arguments["latitude"],
            arguments["longitude"]
        )

    elif name == "text_tool":
        return text_tool(
            arguments["text"],
            arguments["operation"]
        )

    elif name == "wikipedia_tool":
        return wikipedia_tool(
            arguments["topic"]
        )

    return "Unknown tool."


# --------------------------------------------------
# TOOL DEFINITIONS
# --------------------------------------------------

tools = [

    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": "Calculate a mathematical expression.",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "Mathematical expression such as 25 * 48"
                    }
                },
                "required": ["expression"]
            }
        }
    },

    {
        "type": "function",
        "function": {
            "name": "weather_tool",
            "description": "Get current weather using latitude and longitude.",
            "parameters": {
                "type": "object",
                "properties": {
                    "latitude": {
                        "type": "number"
                    },
                    "longitude": {
                        "type": "number"
                    }
                },
                "required": ["latitude", "longitude"]
            }
        }
    },

    {
        "type": "function",
        "function": {
            "name": "text_tool",
            "description": "Perform text operations such as word count, character count, uppercase, lowercase and reverse.",
            "parameters": {
                "type": "object",
                "properties": {
                    "text": {
                        "type": "string"
                    },
                    "operation": {
                        "type": "string",
                        "enum": [
                            "word_count",
                            "character_count",
                            "uppercase",
                            "lowercase",
                            "reverse"
                        ]
                    }
                },
                "required": ["text", "operation"]
            }
        }
    },

    {
        "type": "function",
        "function": {
            "name": "wikipedia_tool",
            "description": "Get a short Wikipedia summary about a topic.",
            "parameters": {
                "type": "object",
                "properties": {
                    "topic": {
                        "type": "string"
                    }
                },
                "required": ["topic"]
            }
        }
    }

]


# --------------------------------------------------
# AI AGENT
# --------------------------------------------------

def run_agent(user_message):

    messages = [
        {
            "role": "system",
            "content": """
You are an intelligent AI tool-calling agent.

Your job is to understand the user's request and select
the correct tool.

Available tools:

1. calculator
   Use for mathematical calculations.

2. weather_tool
   Use for current weather.

3. text_tool
   Use for word counting, character counting,
   uppercase, lowercase and reversing text.

4. wikipedia_tool
   Use for information about a topic.

Always use a tool when appropriate.
Never invent tool results.
Explain the result clearly.
"""
        },
        {
            "role": "user",
            "content": user_message
        }
    ]

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=messages,
        tools=tools,
        tool_choice="auto"
    )

    message = response.choices[0].message

    # ----------------------------------------------
    # No tool required
    # ----------------------------------------------

    if not message.tool_calls:
        return message.content

    # ----------------------------------------------
    # Tool selected
    # ----------------------------------------------

    messages.append(message)

    for tool_call in message.tool_calls:

        tool_name = tool_call.function.name

        arguments = json.loads(
            tool_call.function.arguments
        )

        print(f"\n[Agent selected tool: {tool_name}]")

        result = execute_tool(
            tool_name,
            arguments
        )

        print(f"[Tool result: {result}]")

        messages.append(
            {
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result)
            }
        )

    # ----------------------------------------------
    # Ask LLM to explain tool result
    # ----------------------------------------------

    final_response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=messages
    )

    return final_response.choices[0].message.content


# --------------------------------------------------
# CHAT INTERFACE
# --------------------------------------------------

print("=" * 55)
print("             AI TOOL-CALLING AGENT")
print("=" * 55)

print()
print("Available tools:")
print("1. Calculator")
print("2. Weather")
print("3. Text Utility")
print("4. Wikipedia")
print()
print("Type 'exit' to quit.")
print()


while True:

    user_input = input("You: ")

    if user_input.lower() == "exit":
        print("Goodbye!")
        break

    try:

        result = run_agent(user_input)

        print()
        print("Agent:", result)
        print()

    except Exception as e:

        print()
        print("Agent error:", e)
        print()