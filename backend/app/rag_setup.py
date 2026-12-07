from pathlib import Path                                  # builds file paths that work on Windows
from dotenv import load_dotenv                            # reads the secret key from the .env file
from langchain_google_genai import GoogleGenerativeAIEmbeddings   # the text-to-numbers translator
from langchain_chroma import Chroma                       # the connection to our saved database

# 3 scripts all repeat the same lines (load_dotenv, embeddings, CHROMA_PATH, vector_store).
# If we write them once in a shared file, every other file can import them. A change then happens in one place.

load_dotenv()                                             # load GOOGLE_API_KEY from backend/.env

CHROMA_PATH = Path(__file__).parent.parent / "chroma_db"  # __file__ means "the path of this very file", which is backend/app/rag_setup.py.
# The first .parent gives the app folder.
# The second .parent gives the backend folder.

embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")   # must be the SAME model used to build the DB

vector_store = Chroma(                                    # OPEN the saved database (we are not building a new one)
    collection_name="security_cards",                     # must match the name used in build_kb.py
    embedding_function=embeddings,                        # translator used to embed our search text
    persist_directory=str(CHROMA_PATH),                   # the folder where the data was saved
)