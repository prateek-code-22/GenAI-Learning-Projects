# Indexing of pdf
from langchain_community.document_loaders import PyPDFLoader
from pathlib import Path
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_qdrant import QdrantVectorStore
from dotenv import load_dotenv
import os
import time

load_dotenv()

pdf_path = Path(__file__).parent / "blind75.pdf"

# Load this file
loader = PyPDFLoader(file_path=pdf_path)
docs = loader.load()

# split the docs into chunks
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000, chunk_overlap=400)

chunks = text_splitter.split_documents(documents=docs)

print(f"Total chunks: {len(chunks)}")

# Vector embedding
embedding_model = GoogleGenerativeAIEmbeddings(
    model="models/gemini-embedding-2",
    google_api_key=os.getenv("GOOGLE_API_KEY")
)

# store in db with batching and delays to avoid rate limits
batch_size = 25
delay_between_batches = 15  # seconds

for i in range(0, len(chunks), batch_size):
    batch = chunks[i:i+batch_size]
    print(f"Processing batch {i//batch_size + 1} ({len(batch)} chunks)...")
    
    if i == 0:
        # First batch: create new collection
        vector_store = QdrantVectorStore.from_documents(
            documents=batch,
            embedding=embedding_model,
            url="http://localhost:6333",
            collection_name="DSA_75"
        )
    else:
        # Subsequent batches: add to existing collection
        vector_store.add_documents(batch)
    
    # Wait before next batch (except on last batch)
    if i + batch_size < len(chunks):
        print(f"Waiting {delay_between_batches} seconds before next batch...")
        time.sleep(delay_between_batches)

print("Indexing complete!")









