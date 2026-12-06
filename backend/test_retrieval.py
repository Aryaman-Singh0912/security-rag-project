import json
from pathlib import Path
from langchain_core.documents import Document
from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma

load_dotenv()

embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")


CARDS_PATH = Path(__file__).parent / "knowledge_base" / "cards.json"

CHROMA_PATH = Path(__file__).parent / "chroma_db"   

vector_store = Chroma(                                   # OPEN the saved database, instead of chrome.from_documents which makes the database using chroma 
    collection_name="security_cards",                    # must match the name used in build_kb.py
    embedding_function=embeddings,                       # translator used to embed our search text
    persist_directory=str(CHROMA_PATH),                  # the folder where the data was saved
)
print(len(vector_store.get()["ids"]))                    # how many cards it found

code_chunk = """ 
    user_id = request.args.get('id')
    cursor.execute('SELECT * FROM users WHERE id = ' + user_id)
"""

results = vector_store.similarity_search_with_score(code_chunk, k = 3) #score is a distance from the 10 vectors so a lower score means a lower distance and a lower distance is better

#results will be a list of 3 pairs shaped like [(Document, 0.41), (Document, 0.62), (Document, 0.78)]

for doc, score in results:
    print(doc.metadata["id"], score)