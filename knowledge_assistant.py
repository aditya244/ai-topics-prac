# This example application is not using real RAG, but a workaround, sort of hard coded way

import os
import requests
import json
from dotenv import load_dotenv
from openai import OpenAI
import gradio as gr
import glob
from pathlib import Path

load_dotenv();

api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    print("API KEY not found")
else:
    print("API KEY found")

openai = OpenAI()
MODEL = "gpt-4.1-mini"

knowledge = {}

filenames = glob.glob("knowledge_base/employees/*")

for filename in filenames:
    name = Path(filename).stem.split(' ')[-1]
    with open(filename, "r", encoding="utf-8") as f:
        knowledge[name.lower()] = f.read()

# print(knowledge["chen"])

filenames = glob.glob("knowledge_base/products/*")

for filename in filenames:
    name = Path(filename).stem
    # print(name)
    with open (filename, "r", encoding="utf-8") as f:
        knowledge[name.lower()] = f.read()

print(knowledge.keys())

SYSTEM_PREFIX = """
You represent Insurellm, the Insurance Tech company.
You are an expert in answering questions about Insurellm; its employees and its products.
You are provided with additional context that might be relevant to the user's question.
Give brief, accurate answers. If you don't know the answer, say so.

Relevant context:
"""

def get_relevant_context(message):
    text = ''.join(ch for ch in message if ch.isalpha() or ch.isspace())
    words = text.lower().split()
    relevant_context = []
    for word in words:
        if word in knowledge:
            relevant_context.append(knowledge[word])
    return relevant_context

# better way to write the same method in python

# def get_relevant_context(message):
#     text = ''.join(ch for ch in message if ch.isalpha() or ch.isspace())
#     words = text.lower().split()
#     return [knowledge[word] for word in words if word in knowledge]

# print(get_relevant_context("Who is Robert Chen and Blake?"))

def fetch_additional_context(message):
    relevant_context = get_relevant_context(message)
    if not relevant_context:
        result = "There is no additional context relevant to the user's question."
    else:
        result = "The following additional context might be relevant in answering the user's question: \n\n"
        # another way tp write the below for code
        # join already runs the loop for every item in the relevant_context and adds a line separator in between each element
        result += "\n\n".join(relevant_context)
        # for relevant in relevant_context:
        #     result += relevant + "\n\n"
    return result


# print(fetch_additional_context("Who is Avery Lancaster"))

def chat(message, history):
    system_message = SYSTEM_PREFIX + fetch_additional_context(message)
    messages = [{"role": "system", "content": system_message}] + history + [{"role": "user", "content": message}]
    response = openai.chat.completions.create(model=MODEL, messages=messages)
    print(response.choices[0].message.content)
    return response.choices[0].message.content

view = gr.ChatInterface(chat).launch(inbrowser=True)