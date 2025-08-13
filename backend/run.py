#!/usr/bin/env python3
import os
import sys
import uvicorn
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add the app directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

if __name__ == "__main__":
    # Create necessary directories
    os.makedirs("../uploads", exist_ok=True)
    os.makedirs("../temp", exist_ok=True)
    
    # Check if OpenAI API key is set (unless using local LLM)
    use_local_llm = os.getenv("USE_LOCAL_LLM", "false").lower() == "true"
    openai_key = os.getenv("OPENAI_API_KEY")
    
    if not use_local_llm and (not openai_key or openai_key == "your_openai_api_key_here"):
        print("⚠️  WARNING: OPENAI_API_KEY not set in .env file!")
        print("   Either:")
        print("   1. Set your OpenAI API key in backend/.env")
        print("   2. Or set USE_LOCAL_LLM=true to use Ollama locally")
        print("   3. Some features may not work without proper AI configuration")
        print()
    
    # Start the server
    uvicorn.run(
        "app.main:app",
        host=os.getenv("HOST", "localhost"),
        port=int(os.getenv("PORT", 8000)),
        reload=True,
        reload_dirs=["app"]
    )
