# This example application is to illustrate tool calling with gpt apis

import os
import requests
import json
from dotenv import load_dotenv
from openai import OpenAI
import gradio as gr

load_dotenv();

api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    print("API KEY not found")
else:
    print("API KEY found")

openai = OpenAI()
MODEL = "gpt-4.1-mini"

system_message = """
You are a helpful assistant for an Airline called FlightAI.
Give short, courteous answers, no more than 1 sentence.
Always be accurate. If you don't know the answer, say so.
"""

# def chat(message, history):
#     history = [{"role":h["role"], "content":h["content"]} for h in history]
#     messages = [{"role": "system", "content": system_message}] + history + [{"role": "user", "content": message}]
#     response = openai.chat.completions.create(model=MODEL, messages=messages)
#     return response.choices[0].message.content

# gr.ChatInterface(fn=chat).launch()

# Sample method for a tool call
# fetch the airline price from a dictionary

ticket_prices = {"london": "$799", "paris": "$899", "tokyo": "$1400", "berlin": "$499"}

def get_ticket_price(destination_city):
    print(f"Tool called for city {destination_city}")
    price = ticket_prices.get(destination_city.lower(), "Unkwon ticket price")
    return f"The price of ticket to {destination_city} is {price}"

# get_ticket_price("London")


# json for passing the details of the function for tool calling

price_function = {
    "name": "get_ticket_price",
    "description": "Get the price of a return ticket to the destination city.",
    "parameters": {
        "type": "object",
        "properties": {
            "destination_city": {
                "type": "string",
                "description": "The city that the customer wants to travel to"
            }
        },
        "required": ["destination_city"],
        "additionalProperties": False
    }
}

# This is included in the list of tools

tools = [{"type": "function", "function": price_function}]

# if(response.choices[0].finish_reason=="tool_calls"):

# Why `while` instead of `if` for checking finish_reason == "tool_calls":
#
# Some requests need several rounds of tool calls, where the model can only
# decide on the next call after seeing an earlier result.
# Example: "Find the price to Berlin, and only if it's under $500, check Tokyo."
#   Round 1: model calls get_ticket_price("Berlin") -> gets $499
#   Round 2: model sees $499 < $500, then calls get_ticket_price("Tokyo")
#   Final:   model writes the answer using both prices
#
# With `if`, we handled only one round of tool calls and then returned whatever
# the model said next, so round 2 never ran.
# With `while`, we keep running tools and sending the results back until the
# model replies with a normal answer (finish_reason != "tool_calls").


def chat(message, history):
    history = [{"role":h["role"], "content":h["content"]} for h in history]
    print(message, 'MESSAGE')
    print(history, 'HISTORY')
    messages = [{"role":"system", "content": system_message}] + history + [{"role": "user", "content": message}]
    response = openai.chat.completions.create(model=MODEL, messages=messages, tools=tools)
    print(response.choices[0], 'RESPONSE CHOICES')
    while(response.choices[0].finish_reason=="tool_calls"):
        print("INSIDE TOOL CALLING")
        message = response.choices[0].message
        print("MESSAGE_RESPONSE_CHOICE", message)
        response = handle_tool_calls(message)
        print(response)
        messages.append(message)
        messages.extend(response)
        print(messages, "MESSAGES")
        response = openai.chat.completions.create(model=MODEL, messages=messages, tools=tools)
    print("RESPONSE_BEFORE_RETURN", response.choices[0].message.content)
    return response.choices[0].message.content


# function to handle tool call
def handle_tool_call(message):
    tool_call = message.tool_calls[0]
    if tool_call.function.name == "get_ticket_price":
        arguments = json.loads(tool_call.function.arguments)
        city = arguments.get('destination_city')
        print(f"city", city, "AAAAAAAA")
        price_details = get_ticket_price(city)
        response = {
            "role": "tool",
            "content": price_details,
            "tool_call_id": tool_call.id
        }
    return response

# function to handle multiple tool calls
def handle_tool_calls(message):
    responses = []
    for tool_call in message.tool_calls:
        if tool_call.function.name == "get_ticket_price":
            arguments = json.loads(tool_call.function.arguments)
            city = arguments.get('destination_city')
            print(f"city", city, "AAAAAAAA")
            price_details = get_ticket_price(city)
            responses.append({
                "role": "tool",
                "content": price_details,
                "tool_call_id": tool_call.id
            })
    
    return responses

gr.ChatInterface(fn=chat).launch()