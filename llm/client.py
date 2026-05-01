from anthropic import Anthropic
from ollama import Client
from config import (
    LLM_PROVIDER,
    ANTHROPIC_API_KEY,
    ANTHROPIC_MODEL,
    OLLAMA_BASE_URL,
    OLLAMA_MODEL
)

# Initialize clients
anthropic_client = Anthropic(api_key=ANTHROPIC_API_KEY)
ollama_client = Client(host=OLLAMA_BASE_URL)

def generate(prompt):
    """Generate text using configured LLM provider"""
    
    if LLM_PROVIDER == "ollama":
        return generate_ollama(prompt)
    else:
        return generate_anthropic(prompt)

def generate_anthropic(prompt):
    """Generate response using Anthropic Claude"""
    try:
        message = anthropic_client.messages.create(
            model=ANTHROPIC_MODEL,
            max_tokens=1024,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        return message.content[0].text
    except Exception as e:
        print(f"Anthropic Error: {e}")
        return f"Error with Anthropic API: {str(e)}"

def generate_ollama(prompt):
    """Generate response using Ollama (local model)"""
    try:
        response = ollama_client.generate(
            model=OLLAMA_MODEL,
            prompt=prompt,
            stream=False
        )
        return response['response']
    except Exception as e:
        print(f"Ollama Error: {e}")
        return f"Error with Ollama: Make sure Ollama is running at {OLLAMA_BASE_URL} and model '{OLLAMA_MODEL}' is installed"



