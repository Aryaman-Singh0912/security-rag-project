import json
from pathlib import Path
from langchain_core.documents import Document
from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma
from test_snippets import SNIPPETS


load_dotenv()

embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")
CHROMA_PATH = Path(__file__).parent / "chroma_db" 

vector_store = Chroma(
    collection_name="security_cards",                    # must match the name used in build_kb.py
    embedding_function=embeddings,                       # translator used to embed our search text
    persist_directory=str(CHROMA_PATH),
)


hits = 0

for snippet in SNIPPETS:
    results = vector_store.similarity_search_with_score(snippet["code"], k = 3)
    found_ids = [doc.metadata["id"] for doc, score in results]
    print(snippet["expected"], "->", found_ids) # answer key vs what came back
    if snippet["expected"] in found_ids:
        hits += 1

print(f"{hits} out of {len(SNIPPETS)} found in the top 3") 