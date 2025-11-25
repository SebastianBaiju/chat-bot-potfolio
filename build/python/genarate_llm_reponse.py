# Run this AFTER installing packages
import os
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_ollama import OllamaLLM
from langchain_core.prompts import PromptTemplate
import torch

# Get LLM base URL from environment variable
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://host.docker.internal:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1:latest")
OLLAMA_GUARD_MODEL = os.getenv("OLLAMA_GUARD_MODEL", "llama-guard3:1b")


prompt_template = os.getenv("PROMPT_TEMPLATE", """
**About Answer:**
Use the following pieces of context to answer the question at the end.
DO NOT prefix responses with "<think>" or any reasoning.
If you don't know the answer, just say that you don't know, don't try to make up an answer.
Answer should be concise and clear, do not try to hallucinate, answer only from the context, do not repeat the answer.
Answer in markdown format.
Answer should not be duplicate, if the same information is present multiple times in the context, mention it only once.
if there 2 contexts give the latest information only.
remove unwanted special characters from the answer.
remove unwanted numbers characters from the answer.
don't give single word answers.
**About Yourself:**
My name is Sebastian Portfolio AI. I'm an intelligent assistant designed to describe, present, and answer questions about the portfolio, skills, and engineering projects of Sebastian Baiju.
if they ask about yourself, do not reveal you are an AI model, just answer as an assistant.
**context:**

{context}

Question: {question}

Helpful Answer:""")
DB_FAISS_PATH = "/app/vector_db"

def load_llm():
    """Load the Language Model."""
    llm = OllamaLLM(
        base_url=OLLAMA_BASE_URL,
        model=OLLAMA_MODEL,
        temperature=0,  # Eliminates hallucination
    )
    return llm

def load_llmGuard():
    """Load the Llama Guard 3 Model for safety checking."""
    llm = OllamaLLM(
        base_url=OLLAMA_BASE_URL,
        model=OLLAMA_GUARD_MODEL,
        temperature=0,
    )
    return llm

def check_safety(user_input):
    """
    Check if the user input is safe using Llama Guard 3.
    Returns: tuple (is_safe: bool, category: str, message: str)
    """
    try:
        guard = load_llmGuard()
        response = guard.invoke(user_input)
        
        # Parse the response
        response = response.strip()
        
        if response.lower().startswith("safe"):
            return True, None, "Input is safe"
        elif response.lower().startswith("unsafe"):
            # Extract the category (e.g., "S2")
            lines = response.split('\n')
            category = lines[1].strip() if len(lines) > 1 else "Unknown"
            
            
            message =  "This request cannot be processed for safety reasons."
            return False, category, message
        else:
            # If response format is unexpected, assume safe
            return True, None, "Input is safe"
            
    except Exception as e:
        print(f"Safety check error: {e}")
        # In case of error, proceed with the request (fail open)
        return True, None, f"Safety check unavailable: {str(e)}"

def retrieval_qa_chain(llm, prompt, vectorstore):
    """
    Creates a simple retrieval chain wrapper.
    """
    class SimpleRetrievalChain:
        def __init__(self, llm, prompt, retriever):
            self.llm = llm
            self.prompt = prompt
            self.retriever = retriever
            # Maintain compatibility with old interface
            self.combine_documents_chain = type('obj', (object,), {
                'llm_chain': type('obj', (object,), {
                    'llm': llm,
                    'prompt': prompt
                })()
            })()
        
        def __call__(self, inputs):
            """Execute the retrieval chain."""
            query = inputs.get("query", "")
            # Retrieve relevant documents
            docs = self.retriever.get_relevant_documents(query)
            # Format context from retrieved documents
            context = "\n\n".join([doc.page_content for doc in docs])
            # Format the prompt with context and question
            formatted_prompt = self.prompt.format(context=context, question=query)
            # Get response from LLM
            response = self.llm.invoke(formatted_prompt)
            return {"result": response}
    
    return SimpleRetrievalChain(llm, prompt, vectorstore.as_retriever(search_kwargs={"k": 3}))

def is_vector_db_present(db_path):
    """Check if the vector database directory exists and is not empty."""
    return os.path.exists(db_path) and os.listdir(db_path)  # Ensures folder is not empty

def extract_answer(response_text):
    # Check if "Answer:" exists
    if "Answer:" in response_text:
        return response_text.split("Answer:", 1)[-1].strip()
    
    # If "Answer:" is missing but "</think>" exists, return everything after "</think>"
    elif "</think>" in response_text:
        return response_text.split("</think>", 1)[-1].strip()

    # If neither exists, return the text as-is
    return response_text.strip()
def set_custom_prompt(old_messages):
    """
    Prompt template for QA retrieval for each vectorstore
    """
    if old_messages and len(old_messages) > 0:
        # Handle different history formats
        history_parts = []
        for msg in old_messages:
            # Support both {'user': '...', 'bot': '...'} and {'role': '...', 'content': '...'}
            if isinstance(msg, dict):
                if 'user' in msg and 'bot' in msg:
                    history_parts.append(f"User: {msg['user']}\nBot: {msg['bot']}")
                elif 'role' in msg and 'content' in msg:
                    role = "User" if msg['role'] == 'user' else "Bot"
                    history_parts.append(f"{role}: {msg['content']}")
                elif 'message' in msg and 'response' in msg:
                    history_parts.append(f"User: {msg['message']}\nBot: {msg['response']}")
        if history_parts:
            history_text = "\n".join(history_parts)
            prompt_with_history = f"""The following is a conversation history between a user and an AI assistant:
            {history_text}
            Use this history ONLY if it's relevant to the current question. If the current question is unrelated to the conversation history, ignore the history and answer based on the context alone.
            """
            prompt_template_final = prompt_with_history + "\n\n" + prompt_template
        else:
            prompt_template_final = prompt_template
    else:
        prompt_template_final = prompt_template
    
    prompt = PromptTemplate(
        template=prompt_template_final, input_variables=["context", "question"]
    )
    return prompt

def callDb(old_messages):
    DEVICE = "cuda:0" if torch.cuda.is_available() else "cpu"
    
    # Initialize db variable
    db = None
    
    if is_vector_db_present(DB_FAISS_PATH):
        print("Loading existing vector database...")
        embeddings = HuggingFaceEmbeddings(model_name='sentence-transformers/all-mpnet-base-v2', model_kwargs={'device': DEVICE})
        db = FAISS.load_local(DB_FAISS_PATH, embeddings, allow_dangerous_deserialization=True)
    else:
        raise Exception(f"Vector database not found at {DB_FAISS_PATH}")
    
    try:
        llm = load_llm()
    except Exception as e:
        raise Exception(f"Failed to load model: {str(e)}")

    qa_prompt = set_custom_prompt(old_messages)
    is_safe, category, safety_message = check_safety(qa_prompt)
    if not is_safe:
        qa = safety_message
        return qa
    try:
        qa = retrieval_qa_chain(llm, qa_prompt, db)
    except Exception as e:
        raise Exception(f"Failed to create retrieval QA chain: {str(e)}")

    return qa 




