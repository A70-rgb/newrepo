import os
import asyncio
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv

load_dotenv()

# Optional RAG dependencies (FAISS + HF embeddings)
# IMPORTANT: do not import HuggingFace/transformers at startup.
# We'll load RAG lazily on first /chat request.
DISABLE_RAG = os.getenv("DISABLE_RAG", "0").strip().lower() in {"1", "true", "yes", "y"}

app = Flask(__name__)

# --- RAG (optional, lazy) ---
embeddings = None
vector_store = None
rag_initialized = False


def init_rag_if_needed():
    global embeddings, vector_store, rag_initialized
    if rag_initialized:
        return
    rag_initialized = True

    if DISABLE_RAG:
        print("[INFO] RAG disabled via DISABLE_RAG")
        return

    try:
        # Lazy imports: avoid slow/heavy transformers import during app startup.
        from langchain_community.vectorstores import FAISS as _FAISS
        from langchain_huggingface import HuggingFaceEmbeddings as _HuggingFaceEmbeddings

        embeddings = _HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        vector_store = _FAISS.load_local(
            "faiss_index",
            embeddings,
            allow_dangerous_deserialization=True,
        )
        print("[INFO] RAG initialized")
    except Exception as e:
        embeddings = None
        vector_store = None
        print(f"[WARN] FAISS/RAG disabled: {type(e).__name__}: {e}")


def build_prompt(user_query: str, context: str) -> str:
    return f"""
You are a portfolio assistant. Use the context below to answer questions about the candidate.
If the answer isn't in the context (or if no context is available), say you don't know politely.

Context: {context}
Question: {user_query}
"""


async def invoke_llm(prompt: str) -> str:
    """Invoke LLM using async API to avoid sync/async client issues.

    Also: import ChatOpenAI lazily to avoid transformers import during app startup.
    """
    groq_api_key = os.getenv("GROQ_API_KEY")
    if not groq_api_key:
        raise RuntimeError("GROQ_API_KEY is missing. Set it in your .env or environment variables.")

    # Lazy import: prevents langchain_openai (and its dependencies) from being imported at startup.
    from langchain_openai import ChatOpenAI

    llm = ChatOpenAI(
        model=os.getenv("GROQ_MODEL", "llama-3.1-8b-instant"),
        openai_api_key=groq_api_key,
        base_url="https://api.groq.com/openai/v1",
    )

    # Async invoke
    resp = await llm.ainvoke(prompt)
    return resp.content


@app.route("/")
def home():
    return render_template("main1.html")


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    user_query = (data.get("message") or "").strip()

    if not user_query:
        return jsonify({"error": "Empty message", "success": False}), 400

    # Lazy-load RAG on first /chat request.
    init_rag_if_needed()

    context = ""
    if vector_store is not None:
        docs = vector_store.similarity_search(user_query, k=3)
        context = "\n".join([d.page_content for d in docs])

    prompt = build_prompt(user_query=user_query, context=context)

    try:
        # Flask is sync; run the async LLM call here.
        content = asyncio.run(invoke_llm(prompt))
        return jsonify({"response": content, "success": True})
    except Exception as e:
        return jsonify({"error": str(e), "success": False}), 500


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)

