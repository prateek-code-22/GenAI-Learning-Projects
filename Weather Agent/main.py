from openai import OpenAI
from dotenv import load_dotenv
import os, requests

load_dotenv()

client = OpenAI(
    api_key = os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/"
)

def get_weather(city: str):
    url = f"https://wttr.in/{city.lower()}?format=%C+%t"
    response = requests.get(url)

    if response.status_code == 200:
        return f"The weather in {city} is {response.text}"

    return "Something went wrong"


def main():
    user_query = input("> ")
    response = client.chat.completions.create(
        model = "gemini-2.5-flash",
        messages=[
            {"role": "user", "content": user_query}
        ]
    )

    print(f"bot: {response.choices[0].message.content}")

city = input("Enter city > ")
print(get_weather("city"))