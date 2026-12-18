# This example application is to illustrate tool calling with gpt apis

import os
import requests
import json
from dotenv import load_dotenv
from openai import OpenAI
import gradio as gr
import sqlite3

DB = "prices.db"

with sqlite3.connect(DB) as conn:
    cursor = conn.cursor()
    cursor.execute('CREATE TABLE IF NOT EXISTS prices (city TEXT PRIMARY KEY, price REAL)')
    conn.commit()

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
Give short, courteous answers, no more than 1` sentence.
Always be accurate. If you don't know the answer, say so.
"""

# Sample method for a tool call
# fetch the airline price from a dictionary

ticket_prices = {"london": "$799", "paris": "$899", "tokyo": "$1400", "berlin": "$499", "mumbai": "$999"}

def set_ticket_price(destination_city, price):
    with sqlite3.connect(DB) as conn:
        cursor = conn.cursor()
        cursor.execute('INSERT INTO prices (city, price) VALUES (?,?) ON CONFLICT(city) DO UPDATE SET price = ?', (destination_city.lower(), price, price))
        conn.commit()

for destination_city, price in ticket_prices.items():
    set_ticket_price(destination_city, price)


def get_ticket_price(destination_city):
    print(f"DATABASE TOOL CALLED: Getting prices for {destination_city}", flush=True)
    with sqlite3.connect(DB) as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT price FROM prices WHERE city = ?', (destination_city.lower(),))
        result = cursor.fetchone()
        result_to_return = f"Ticket price to {destination_city} is ${result[0]}" if result else "No price data available for tis city"
        print(result_to_return)
        return result_to_return

get_ticket_price("Mumbai")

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

# for the below chat method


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

# Note

# Gradio keeps track of the history thus we directly use the history parameter
# but while building prod apps it we will need to store history somewhere in a db
# as grdio doesn't keep track / history of the tool callings.

# if condition can be refactored in the line 112 when there will be multiple methods
# we can simply search for what method string is there, and call that directly.