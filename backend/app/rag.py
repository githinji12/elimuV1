# app/rag.py
import os

# NEW correct imports
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings

# Groq is NOT from langchain anymore
from groq import Groq

# -----------------------------
# Sample curriculum documents
# -----------------------------
curriculum_docs = [
    "Grade 4 Science: Plants make food through photosynthesis using sunlight.",
    "Grade 6 Math: Fractions represent parts of a whole.",
    "Grade 8 Kiswahili: Methali ni semi zenye maana ya ndani."
]

# -----------------------------
# Step 1: Chunk documents
# -----------------------------
text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
docs = []
for doc in curriculum_docs:
    docs.extend(text_splitter.create_documents([doc]))

# -----------------------------
# Step 2: Embeddings
# -----------------------------
embedding_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

# -----------------------------
# Step 3: Vector DB
# -----------------------------
vectorstore = Chroma.from_documents(
    docs,
    embedding_model,
    persist_directory="chroma_db"
)

retriever = vectorstore.as_retriever()

# -----------------------------
# Step 4: Groq LLM Wrapper
# -----------------------------
from app.config import settings

groq_client = Groq(api_key=settings.GROQ_API_KEY)


def generate_answer(context, question):
    response = groq_client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "system",
                "content": "You are Elimu AI, a helpful bilingual tutor."
            },
            {
                "role": "user",
                "content": f"Context: {context}\n\nQuestion: {question}"
            }
        ]
    )
    return response.choices[0].message.content

# -----------------------------
# Step 5: RAG Function
# -----------------------------
def rag_answer(query: str) -> str:
    docs = retriever.invoke(query)  # FIXED

    context = "\n".join([doc.page_content for doc in docs])

    answer = generate_answer(context, query)
    return answer or "No response generated."  # FIXED