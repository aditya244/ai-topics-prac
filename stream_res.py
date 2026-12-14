import os
import requests
import json
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv();

api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    print("API KEY not found")
else:
    print("API KEY found")

def takeUserInput():
    user_prompt = input("Please write your prompt to AI \n\n")
    return user_prompt

messages = [
        {"role": "system", "content": "You are an chat assistant for a computer science major student."},
    ]

# def start_chat():
        # streamResponseFromAI()

def streamResponseFromAI():
    client = OpenAI() 
    isExitRequested = False
    while isExitRequested != True:
        user_message = takeUserInput()
        if user_message.lower().strip() == "exit":
            #isExitRequested = True
            return
        messages.append({"role": "user", "content": user_message})
        # response = client.chat.completions.stream 
        response = client.chat.completions.create(
            model="gpt-5-mini",
            messages=messages,
            reasoning_effort="minimal",
            # stream=True
        ) 
        print(response.choices[0].message.content, "\n\n")
        messages.append({"role": "assistant", "content": response.choices[0].message.content})

streamResponseFromAI()