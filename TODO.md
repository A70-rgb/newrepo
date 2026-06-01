# TODO

- [ ] Update `appnew.py` to avoid heavy HuggingFace/transformers imports at startup (lazy/guarded FAISS+HuggingFace embeddings loading).
- [ ] Add an env switch `DISABLE_RAG` to force RAG off.
- [ ] Ensure Flask server starts and `/chat` still works when RAG is disabled.
- [ ] Re-run `python appnew.py` to confirm no import hang.

