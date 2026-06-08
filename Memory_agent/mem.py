from google import genai
from mem0 import Memory
import os, json
from dotenv import load_dotenv

load_dotenv()

client = genai.Client(
    api_key = os.getenv("GOOGLE_API_KEY")
)

GEMINI_API_KEY = os.getenv("GOOGLE_API_KEY")

config = {
    "version": "v1.1",
    "embedder": {
        "provider": "gemini",
        "config": {"api_key": os.getenv("GOOGLE_API_KEY") , "model": "models/gemini-embedding-2"}
    },
    "llm": {
        "provider": "gemini",
        "config": {"api_key": os.getenv("GOOGLE_API_KEY") , "model": "gemini-2.5-flash"}
    },
    "graph_store":{
        "provider": "neo4j",
        "config": {
            "url": os.getenv("NEO_URL"),
            "username": os.getenv("NEO_USERNAME"),
            "password": os.getenv("NEO_PASSWORD")
        }
    },
    "vector_store":{
        "provider": "qdrant",
        "config": {
            "host": "localhost",
            "port": 6333,
            "collection_name": "chatMemory",
            "embedding_model_dims": 768
        }
    }
}

mem_client = Memory.from_config(config)

while True:
    user_query = input(">_ ")

    search_memory = mem_client.search(query=user_query,filters={"user_id": "chat_01"})
    
    memories = [
        f"ID: {mem.get("id")}\nMemory: {mem.get("memory")}" for mem in search_memory.get("results")
    ]

    print("FOUND Memories", memories)

    SYSTEM_PROMPT = f"""
        Here is the context about the user:
        {json.dumps(memories)}    

    """

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=SYSTEM_PROMPT + "\n\n" + user_query
        )

    ai_response = response.text
    print("AI:", ai_response)

    mem_client.add(
        user_id="chat_01",
        messages=[
            {"role": "user", "content": user_query},
            {"role": "assistant", "content": ai_response}

        ]
    )

    print("Memory has been saved")
