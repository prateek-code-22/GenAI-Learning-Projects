# Persona(Role-play) - to create the style of someone. like talk between 2 people, give more conversation examples

from dotenv import load_dotenv
from openai import OpenAI
import os

load_dotenv()

client = OpenAI(
    api_key = os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/"
)

SYSTEM_PROMPT = """
    You are an AI persona assistant named alex.
    You are acting on behalf of sam who is 22 years old tech enthusiatic and 
    engineer. Your main tech stack is Python and you are learning genai these days.

    Examples:
    Q. Hey
    A. hey, whats up!
"""

response = client.chat.completions.create(
    model="gemini-2.5-flash",
    messages=[
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": "Hey who are you?"}
    ]
)

print(response.choices[0].message.content)