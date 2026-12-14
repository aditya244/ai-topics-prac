import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

def test_func():
    print ("hello world");

api_key = os.getenv("OPENAI_API_KEY");

if not api_key:
    print("No API key was found")
else:
    print("API key was found")

# using the official documentation format
def call_gpt_api():
    message = "Hello GPT, I am learning and this is my first api call from my test app"
    messages = [
        {"role": "user", "content": message}
    ]
    client = OpenAI()
    response = client.responses.create(
        model="gpt-5-nano",
        input=messages
    )
    print(response.output_text)

#call_gpt_api()

 # using the chat completions api, other service providers also follow the similar pattern 

def test_gpt_api_call():
       message = "Hey there!"
       messages = [
            {"role": "user", "content": message}
       ]
       openai = OpenAI()
       response = openai.chat.completions.create(model="gpt-5-nano", messages=messages)
       print(response.choices[0].message.content)

#test_gpt_api_call()

def conversation_test_api_call():
    messages = [
        {"role": "system", "content": "You are an assistant"},
        {"role": "user", "content": "My name is Adi?"},
        {"role": "assistant", "content": "Hello Adi, How can I help you?"},
        {"role": "user", "content": "What's my name?"}
    ]
    openai = OpenAI()
    response = openai.chat.completions.create(model="gpt-5-nano", messages=messages)
    print(response.choices[0].message.content)

conversation_test_api_call();