from flask import Flask, request, jsonify, Response, stream_with_context
from flask_cors import CORS
from python.genarate_llm_reponse import callDb, check_safety
import os
import re

app = Flask(__name__)

# Get CORS origins from environment variable
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:4200").split(",")
# Support wildcards by using regex pattern for sebastianbaiju.com subdomains
CORS(app, 
     resources={r"/*": {
         "origins": [r"https?://.*\.sebastianbaiju\.com", r"https?://sebastianbaiju\.com", "http://localhost:4200", "http://localhost"],
         "supports_credentials": True,
         "allow_headers": ["Content-Type", "Authorization"],
         "methods": ["GET", "POST", "OPTIONS"]
     }})

def generate_response(message, old_messages):
    """
    Generator function that simulates streaming chatbot responses.
    Replace this with your actual chatbot logic.
    """
    chain = callDb(old_messages)

    # Use invoke instead of get_relevant_documents
    relevant_docs = chain.retriever.invoke(message)
    chunkData=""
    for chunk in chain.combine_documents_chain.llm_chain.llm.stream(
        chain.combine_documents_chain.llm_chain.prompt.format(
            context="\n\n".join([doc.page_content for doc in relevant_docs]),
            question=message
        )
    ):

        chunkData = chunkData + chunk     
        yield chunkData


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint."""
    return jsonify({'status': 'healthy'}), 200


@app.route('/chat/stream', methods=['POST'])
def chat_stream():
    """
    Streaming endpoint for chatbot responses.
    Expects JSON with 'message' field and optional 'history' field.
    """
    data = request.get_json()
    
    if not data or 'message' not in data:
        return jsonify({'error': 'Message is required'}), 400
    
    user_input = data['message']
    old_messages = data.get('history', [])  # Get chat history, default to empty list

    
    return Response(
        stream_with_context(generate_response(user_input, old_messages)),
        mimetype='text/event-stream',
        headers={
            'Cache-Control': 'no-cache',
            'X-Accel-Buffering': 'no'
        }
    )


if __name__ == '__main__':
    app.run(debug=True, port=5000)
