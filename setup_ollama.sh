#!/bin/bash

# Setup script for Ollama with Qwen model

echo "================================"
echo "AUTOSAR AI Assistant - Ollama Setup"
echo "================================"

# Check if Ollama is installed
if ! command -v ollama &> /dev/null; then
    echo "❌ Ollama is not installed!"
    echo ""
    echo "Please install Ollama from: https://ollama.ai"
    echo ""
    echo "On macOS:"
    echo "  brew install ollama"
    echo ""
    echo "On Linux:"
    echo "  curl https://ollama.ai/install.sh | sh"
    echo ""
    exit 1
fi

echo "✓ Ollama is installed"
echo ""

# Offer model size options
echo "Select Qwen model size:"
echo "1) qwen2:1.5b  (smallest, ~1GB, fastest)"
echo "2) qwen2:7b    (medium, ~4GB, balanced)"
echo "3) qwen2:14b   (larger, ~8GB, better quality)"
echo ""
read -p "Enter your choice (1-3): " choice

case $choice in
    1)
        MODEL="qwen2:1.5b"
        ;;
    2)
        MODEL="qwen2:7b"
        ;;
    3)
        MODEL="qwen2:14b"
        ;;
    *)
        echo "Invalid choice. Using default qwen2:7b"
        MODEL="qwen2:7b"
        ;;
esac

echo ""
echo "Pulling model: $MODEL"
echo "This may take a few minutes..."
echo ""

ollama pull $MODEL

if [ $? -eq 0 ]; then
    echo ""
    echo "✓ Model downloaded successfully!"
    echo ""
    echo "To use this model with AUTOSAR AI Assistant:"
    echo "1. Update your .env file:"
    echo "   LLM_PROVIDER=ollama"
    echo "   OLLAMA_MODEL=$MODEL"
    echo ""
    echo "2. Start Ollama (in a separate terminal):"
    echo "   ollama serve"
    echo ""
    echo "3. Run the FastAPI server:"
    echo "   uvicorn app:app --reload"
    echo ""
else
    echo "❌ Failed to pull model. Please check your internet connection."
    exit 1
fi
