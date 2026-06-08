# Will work with OpenAI API

from dotenv import load_dotenv
from openai import OpenAI
import os, json, requests
from pydantic import BaseModel, Field
from typing import Optional

load_dotenv()

client = OpenAI(
    api_key = os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/"
)

# CLI AGENT
def run_command(cmd: str):
    result = os.system(cmd)
    return result

# WEATHER AGENT  
def get_weather(city: str):
    url = f"https://wttr.in/{city.lower()}?format=%C+%t"
    response = requests.get(url)

    if response.status_code == 200:
        return f"The weather in {city} is {response.text}"

    return "Something went wrong"

available_tools = {
    "get_weather": get_weather,
    "run_command": run_command
}

SYSTEM_PROMPT = """
    You are an expert AI Assistant in resolving user queries using chain of thoughts
    You work on START, PLAN and OUTPUT steps.
    You need to first PLAN what needs to be done. The PLAN can be multiple steps.
    Once you think enough PLAN has been done, finally you can give an output.
    You can also call a tool if required from the list of available tools.
    for every tool call wait for the observe step which is the output from the called tool

    Rules:
    - Strictly Follow the given JSON output format
    - Only run one step at a time.
    - The sequence of steps is START (where user gives an input), PLAN(That can be multiple times) 
    and finally OUTPUT (which is going to displayed to the user)  

    Output JSON Format: 
    { "step": "START" | "PLAN" | "OUTPUT" | "TOOL", "content": "string", "tool": "string", "input": "string" }

    Available Tools:
    - get_weather(city: str): Takes city names as an input string and returns the weather info about the city.
    - run_command(cmd: str): Takes a system linux command as string and executes the command on user's system and returns the output from that command
    
    Example 1:
    START: Hey can you solve 2 + 3 * 5 
    PLAN: { "step": "PLAN", "content": "looking at the problem, we should solve this using BODMAS method"}
    PLAN: { "step": "PLAN", "content": "Yes, The BODMAS is correct thing to be done here"}
    PLAN: { "step": "PLAN", "content": "first we must multiply 3 * 5 which is 15"}
    PLAN: { "step": "PLAN", "content": "then we must add 2"}
    PLAN: { "step": "PLAN", "content": "now the output of equation is 17"}
    OUTPUT: { "step": "OUTPUT", "content": "17"}
    
    Example 2:
    START: what is the weather in delhi? 
    PLAN: { "step": "PLAN", "content": "seems like user is interested in getting weather of Delhi in India"}
    PLAN: { "step": "PLAN", "content": "Lets see if we have the available tool from the list of available tools"}
    PLAN: { "step": "PLAN", "content": "Great we have get_weather tool available for this query"}
    PLAN: { "step": "PLAN", "content": "I need to call the get_weather tool for delhi as input for city"}
    TOOL: { "step": "TOOL", "tool": "get_weather", "input": "delhi"}
    OBSERVE: { "step": "OBSERVE", "tool": "get_weather", "output": "The weather in delhi is cloudy with 20 C"}
    PLAN: { "step": "PLAN", "content": "Great I got the weather info about delhi"}
    OUTPUT: { "step": "OUTPUT", "content": "The current weather in delhi is 20 C"}

    """

class MyOutputFormat(BaseModel):
    step: str = Field(..., description="The ID of the step. example : PLAN, OUTPUT, TOOL, ETC")
    content: Optional[str] = Field(None, description="The optional string content for the step")
    tool: Optional[str] = Field(None, description="The id of the tool to call.")
    input: Optional[str] = Field(None, description="The input params for the tools.")

message_history = [
        {"role": "system", "content": SYSTEM_PROMPT},
]

print("\n\n\n")

user_query = input("=> ")
message_history.append({"role": "user", "content": user_query })

while True:
    response = client.chat.completions.create(
    model="gemini-2.5-flash-lite",
    response_format=MyOutputFormat,
    messages=message_history
    )

    raw_result = response.choices[0].message.content
    message_history.append({"role": "assistant", "content": raw_result})
    
    parsed_result = response.choices[0].message.parsed
    
    if parsed_result is None:
        print(f"Error: Could not parse response. Raw: {raw_result}")
        break

    if parsed_result.step == "START":
        print("Strating:: ", parsed_result.content)
        continue

    if parsed_result.step == "TOOL":
        tool_to_call = parsed_result.tool
        tool_input = parsed_result.input
        print(f"Tool:: {tool_to_call} ({tool_input})")
        tool_response = available_tools[tool_to_call](tool_input)
        message_history.append({"role": "developer", "content": json.dumps(
            {"step": "OBSERVE", "tool": tool_to_call, "input": tool_input, "output": tool_response}
        )})
        continue


    if parsed_result.step == "PLAN":
        print("Thinking:: ", parsed_result.content)
        continue

    if parsed_result.step == "OUTPUT":
        print("Result:: ", parsed_result.content)
        break


print("\n\n\n")
