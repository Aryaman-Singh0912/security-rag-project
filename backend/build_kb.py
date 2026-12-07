#reads cards.json, turns each card into numbers, and saves them into chroma_db. you run it only when the cards change.

import json
from pathlib import Path
from langchain_core.documents import Document
from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma

load_dotenv()

embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")


CARDS_PATH = Path(__file__).parent / "knowledge_base" / "cards.json"

CHROMA_PATH = Path(__file__).parent / "chroma_db"       # folder where the database will be saved


with open (CARDS_PATH, encoding="utf-8") as f: #we are using a custom loader instead of a json loader because we want to split the attributes in a custom way in page content and metadata, this function will load the file in cards_path and promises to close it as soon as its finished

    #for encoding: text files are stored as bytes and an encoding is the rule for turning bytes into characters. UTF-8 is the standard one.

    cards = json.load(f) #It reads the whole opened file and converts the JSON into Python objects.
                         #Your [ ... ] becomes a Python list, and each { ... } card becomes a dictionary (a set of named fields).
                         #So cards ends up as a list of 10 dictionaries, and cards[0]["name"] would be "SQL Injection"




def card_to_document(card):                                # card = ONE card (a dictionary)
    red_flags_text = "; ".join(card["red_flags"])          # red flags in json is a list of 4 strings , this function makes it 1 string with ; between each string with the "; ".join() part 
    page_content = (                                       # building the searchable text that gets embedded into the vectors, this will remain a string while metadata will remain a dictionary
        f"{card['name']}. {card['description']}\n"         # line 1: name + description seperated by a dot
        f"Red flags: {red_flags_text}\n"                   # line 2: the red flags
        f"Example: {card['bad_example']}"                  # line 3: the bad code example
    )

    metadata = {                                           # the labels that travel with the text, is a dictionary 
        "id": card["id"],                                  # short name, e.g. sql-injection
        "name": card["name"],                              # readable name for the report
        "cwe_id": card["cwe_id"],                          # e.g. CWE-89
        "related_cwes": ", ".join(card["related_cwes"]),   # list -> one string
        "owasp": card["owasp"],                            # e.g. A05:2025 Injection
        "severity": card["severity"],                      # default severity
        "languages": ", ".join(card["languages"]),         # list -> one string
        "fix": card["fix"],                                # the recommended fix
        "sources": ", ".join(card["sources"]),             # list of links -> one string
        "shelf": card.get("shelf", "web"),                 # "give me the card's shelf field, and if the card has none, use "web"
    }
    return Document(page_content=page_content, metadata=metadata)  # pack text + labels into the langchain document object


documents = []
for card in cards:
    documents.append(card_to_document(card))

vector_store = Chroma.from_documents(                   # building knowledge base and then      embedding every document and store it
    documents=documents,                                # the list of 10 Documents
    embedding=embeddings,                               # the Gemini translator
    collection_name="security_cards",                   # name of our group of vectors inside the database
    persist_directory=str(CHROMA_PATH),                 # where to save the files, without it, the databse would only live in memory and vanish when script ends , it needs a plain string so we wrap the path in str()
    ids=[doc.metadata["id"] for doc in documents],      # each card's own id, e.g. "sql-injection", is custom instead of the vector store randomly assigning them
)
print(len(vector_store.get()["ids"]))                   # how many cards are stored