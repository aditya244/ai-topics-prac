import gradio as gr
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv();

api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    print("API KEY not found")
else:
    print("API KEY found")



def shout(text):
    print(f"Shout has been called with {text}")
    return text.upper()

shout("hello")

# gr.Interface(fn=shout, inputs="textbox", outputs="textbox", flagging_mode="never").launch(inbrowser=True, auth=("aditya", "aditya"))

system_message = "You are a helpful chat assistant."

def test_gpt_api_call(user_prompt):
       system_message = "You are a helpful chat assistant."
       messages = [
            {"role": "system", "content": system_message},
            {"role": "user", "content": user_prompt}
       ]
       openai = OpenAI()
       response = openai.chat.completions.create(model="gpt-4o-mini", messages=messages)
       print(response.choices[0].message.content)
       return response.choices[0].message.content


message_input = gr.Textbox(label="Your message", info="Enter a message for GPT", lines=7)
message_output = gr.Textbox(label="Response:", lines=8)

# view = gr.Interface(
#      fn=test_gpt_api_call,
#      title="GPT",
#      inputs=[message_input],
#      outputs=[message_output],
#      examples=["hello", "howdy"],
#      flagging_mode="never"
# ).launch()

# new system message for gpt call with markdown, resuing the above method
system_message = "You are a helpful assistant responds in markdown without code blocks"

message_input = gr.Textbox(label="Your Message", info="Enter a message for GPT", lines=7)
message_output = gr.Markdown(label="Response:")

# view = gr.Interface(
#           fn=test_gpt_api_call,
#           title="GPT",
#           inputs=[message_input],
#           outputs=[message_output],
#           examples=[
#                "Explain the transformer architecture to a layman",
#                "Explain the transformer architecture to an aspiring AI engineer"
#           ],
#           flagging_mode="never"
#      )

# view.launch()


def stream_gpt(prompt):
     openai = OpenAI()
     messages = [
          {"role": "system", "content": system_message},
          {"role": "user", "content": prompt}
     ]
     stream = openai.chat.completions.create(
          model="gpt-4.1-mini",
          messages=messages,
          stream=True
     )
     result = ""
     for chunk in stream:
          result += chunk.choices[0].delta.content or ""
          yield result


view = gr.Interface(
          fn=stream_gpt,
          title="GPT",
          inputs=[message_input],
          outputs=[message_output],
          examples=[
               "Explain the transformer architecture to a layman",
               "Explain the transformer architecture to an aspiring AI engineer"
          ],
          flagging_mode="never"
     )

view.launch()