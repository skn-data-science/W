import os
import requests
import json
from sentence_transformers import SentenceTransformer
import faiss
import streamlit as st


# Get the API key from an environment variable
API_KEY = os.getenv("GEMINI_API_KEY")
if not API_KEY:
    raise ValueError("GEMINI_API_KEY environment variable not set")

# Endpoint and model
URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={API_KEY}"

# Load the chunks from a JSON file
def load_chunks(json_file):
    with open(json_file, 'r') as file:
        return json.load(file)

def retrieve_relevant_chunks(query, chunks, model, top_k=3):
    # Create list of texts
    texts = [chunk['content'] for chunk in chunks]
    
    # Compute embeddings for chunks
    chunk_embeddings = model.encode(texts, convert_to_numpy=True).astype('float32')
    
    # Build FAISS index (cosine similarity requires normalized vectors)
    faiss.normalize_L2(chunk_embeddings)

    embedding_dim = chunk_embeddings.shape[1]
    if not os.path.exists("faiss_index.index"):
        index = faiss.IndexFlatIP(embedding_dim)
        index.add(chunk_embeddings)
        faiss.write_index(index, "faiss_index.index")
    else:
     index = faiss.read_index("faiss_index.index")


    # Encode and normalize query embedding
    query_embedding = model.encode([query], convert_to_numpy=True).astype('float32')
    faiss.normalize_L2(query_embedding)

    # Search
    distances, indices = index.search(query_embedding, top_k)

    # Return top_k most relevant chunks
    return [chunks[i] for i in indices[0]]

def get_configs():
    # Load the chunks from the stored JSON file
    chunks = load_chunks("output_chunks.jsonl")
    rag_prompt_config = load_chunks("rag_prompt_config.jsonl")[0]
    base_chunk = rag_prompt_config['base_chunk']
    system_prompt = rag_prompt_config['system_prompt']
    history = ""
    return chunks, base_chunk, system_prompt, history

def construct_prompt(query, chunks, model, base_chunk, system_prompt, history):
    # Retrieve the top 3 most relevant chunks for the query
        relevant_chunks = retrieve_relevant_chunks(query, chunks, model, top_k=3)

        # Construct the full prompt by appending relevant chunks to the query
        prompt = f"{system_prompt}\n{history}\nContext:\n"
        for i, chunk in enumerate(relevant_chunks):
            prompt += f"- ({chunk['source']}) {chunk['content']}\n"
        prompt += f"- ({base_chunk['source']}) {base_chunk['content']}\n"

        return prompt

def get_answer(prompt):
    prompt_data = {
            "contents": [
                {
                    "parts": [{"text": prompt}]
                }
            ]
        }

    # Send the request to the Gemini API
    response = requests.post(
        URL,
        headers={"Content-Type": "application/json"},
        data=json.dumps(prompt_data)
    )

    # Output the response with nice formatting
    answer = None
    response_json = response.json()
    if 'candidates' in response_json and response_json['candidates']:
        answer = response_json['candidates'][0]['content']['parts'][0]['text']
    return answer
def main():
    """Streamlit UI for the chatbot with continuous chat."""
    st.title("Czat Maszyny W")
    model = SentenceTransformer('all-MiniLM-L6-v2')

    # Initialize session state for history if not already done
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []  # list of (role, message) tuples

    # Load the chunks and configuration (only once)
    if "chunks" not in st.session_state:
        chunks, base_chunk, system_prompt, _ = get_configs()
        st.session_state.chunks = chunks
        st.session_state.base_chunk = base_chunk
        st.session_state.system_prompt = system_prompt

    # Show the existing chat history
    for role, message in st.session_state.chat_history:
        st.chat_message(role).write(message)

    # Get user query
    query = st.chat_input("Zadaj pytanie")

    if query:
        st.chat_message("user").write(query)
        st.session_state.chat_history.append(("user", query))

        # Build history text for context (excluding system prompt)
        history_text = ""
        for role, msg in st.session_state.chat_history:
            if role == "user":
                history_text += f"User query: {msg}\n"
            elif role == "assistant":
                history_text += f"Gemini response: {msg}\n"

        # Construct prompt with relevant context
        prompt = construct_prompt(
            query,
            st.session_state.chunks,
            model,
            st.session_state.base_chunk,
            st.session_state.system_prompt,
            history_text
        )

        answer = get_answer(prompt)
        if answer is None:
            st.error("Nie udało się uzyskać odpowiedzi z Gemini API.")
            return

        # Display and store the assistant's response
        st.chat_message("assistant").write(answer)
        st.session_state.chat_history.append(("assistant", answer))

if __name__ == "__main__":
    main()