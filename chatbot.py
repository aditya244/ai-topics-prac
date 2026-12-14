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

system_message = "You are a helpful assistant"

def chat(message, history):
    history = [{"role":h["role"], "content": h["content"]} for h in history]
    messages = [{"role": "system", "content": system_message}] + history + [{"role": "user", "content": message}]
    stream = openai.chat.completions.create(model=MODEL, messages=messages, stream=True)
    response = ""
    for chunk in stream:
        response += chunk.choices[0].delta.content or ''
        yield response
    # response = openai.chat.completions.create(model=MODEL, messages=messages)
    #return response.choices[0].message.content

gr.ChatInterface(fn=chat).launch()