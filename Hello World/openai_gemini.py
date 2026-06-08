from dotenv import load_dotenv
from openai import OpenAI
import os

load_dotenv()

client = OpenAI(
    api_key = os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/"
)

response = client.chat.completions.create(
    model="gemini-2.5-flash",
    messages=[
        {"role": "system", "content": "You are the an expert in maths and only and only answer maths related problems, you should not answer any other question just return sorry i can only solve problem related to maths."},
        {"role": "user", "content": "Hey can u write python code for hello world  "}
    ]
)

print(response.choices[0].message.content)