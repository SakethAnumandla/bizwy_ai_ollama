import os
import json
import requests
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

# Configure for Ollama Cloud API or Local Ollama
api_key = os.getenv("OLLAMA_API_KEY")
base_url = os.getenv("OLLAMA_BASE_URL", "https://api.ollama.com/v1")
model = os.getenv("MODEL_NAME", "llama3.2")
use_local = os.getenv("USE_LOCAL_OLLAMA", "false").lower() == "true"
use_mock = os.getenv("USE_MOCK_RESPONSE", "false").lower() == "true"

# If using local Ollama, override base_url and remove API key requirement
if use_local or base_url.startswith("http://localhost"):
    base_url = "http://localhost:11434/v1"
    api_key = None  # Local Ollama doesn't require API key

# Initialize Ollama client (OpenAI-compatible API)
client = None
if not use_mock:
    if api_key:
        client = OpenAI(api_key=api_key, base_url=base_url)
    else:
        client = OpenAI(base_url=base_url)  # Local Ollama without API key


def _generate_mock_response(product_name: str) -> dict:
    """Generate a mock response for testing when API is unavailable"""
    product_lower = product_name.lower()
    
    # Simple mock data based on product type
    if "mouse" in product_lower:
        return {
            "title": f"Wireless {product_name.title()}",
            "short_description": f"A high-quality {product_name} with ergonomic design and wireless connectivity.",
            "key_features": [
                "Wireless connectivity (2.4GHz)",
                "Ergonomic design",
                "Long battery life (12+ months)",
                "Precise tracking",
                "Plug and play"
            ],
            "estimated_price_range": "$20-$50"
        }
    elif "laptop" in product_lower or "computer" in product_lower:
        return {
            "title": f"Laptop Computer",
            "short_description": f"A modern {product_name} with powerful performance and sleek design.",
            "key_features": [
                "High-performance processor",
                "SSD storage",
                "Long battery life",
                "HD display",
                "Lightweight design"
            ],
            "estimated_price_range": "$500-$1500"
        }
    elif "keyboard" in product_lower:
        return {
            "title": f"Mechanical Keyboard",
            "short_description": f"A premium {product_name} with mechanical switches for superior typing experience.",
            "key_features": [
                "Mechanical switches",
                "Backlit keys",
                "Ergonomic design",
                "Durable construction",
                "USB connectivity"
            ],
            "estimated_price_range": "$50-$200"
        }
    else:
        return {
            "title": product_name.title(),
            "short_description": f"A quality {product_name} with excellent features and reliable performance.",
            "key_features": [
                "High quality materials",
                "User-friendly design",
                "Reliable performance",
                "Good value for money"
            ],
            "estimated_price_range": "$30-$100"
        }


def fetch_product_info(product_name: str) -> dict:
    """
    Fetch structured product information from Ollama AI.
    
    Args:
        product_name: Name of the product to get information for
        
    Returns:
        Dictionary with product information including title, description, features, and price
    """
    # Use mock response if enabled
    if use_mock:
        mock_data = _generate_mock_response(product_name)
        return {
            "success": True,
            "product_name": product_name,
            "data": mock_data
        }
    
    prompt = f"""Provide structured ecommerce information for the product: {product_name}

Return a valid JSON object with the following structure:
{{
    "title": "Product title",
    "short_description": "Brief product description",
    "key_features": ["feature1", "feature2", "feature3"],
    "estimated_price_range": "price range in USD"
}}

Only return the JSON object, no additional text."""

    try:
        # Ollama API call with JSON format request
        response = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "system",
                    "content": "You are a helpful ecommerce assistant. Always respond with valid JSON only, no markdown formatting, no code blocks."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.7,
            max_tokens=500
        )
        
        result_text = response.choices[0].message.content.strip()
        
        # Try to parse as JSON, if it's wrapped in markdown code blocks, extract it
        if "```json" in result_text:
            result_text = result_text.split("```json")[1].split("```")[0].strip()
        elif "```" in result_text:
            result_text = result_text.split("```")[1].split("```")[0].strip()
        
        # Parse JSON response
        try:
            product_data = json.loads(result_text)
            return {
                "success": True,
                "product_name": product_name,
                "data": product_data
            }
        except json.JSONDecodeError:
            # If JSON parsing fails, return the raw text
            return {
                "success": True,
                "product_name": product_name,
                "data": {
                    "raw_response": result_text,
                    "title": product_name,
                    "short_description": result_text[:200] if len(result_text) > 200 else result_text,
                    "key_features": [],
                    "estimated_price_range": "N/A"
                }
            }
            
    except Exception as e:
        error_msg = str(e)
        
        # Provide more helpful error messages
        if "unauthorized" in error_msg.lower() or "401" in error_msg:
            if use_local or "localhost" in base_url:
                error_msg = (
                    "Local Ollama connection failed. Please ensure:\n"
                    "1. Ollama is installed and running locally\n"
                    "2. Start Ollama: 'ollama serve' or run 'ollama pull llama3.2'\n"
                    "3. Check if Ollama is accessible at http://localhost:11434\n"
                    f"Error details: {error_msg}"
                )
            else:
                error_msg = (
                    f"Ollama Cloud authentication failed. Please verify:\n"
                    f"1. Your OLLAMA_API_KEY is correct and active\n"
                    f"2. The API key has proper permissions for the model\n"
                    f"3. The base URL is correct: {base_url}\n"
                    f"4. Try using local Ollama by setting USE_LOCAL_OLLAMA=true in .env\n"
                    f"5. OR enable mock mode for testing: USE_MOCK_RESPONSE=true in .env\n"
                    f"Error details: {error_msg}"
                )
        elif "404" in error_msg or "not found" in error_msg.lower():
            error_msg = (
                f"Endpoint not found. Please check:\n"
                f"1. Base URL is correct: {base_url}\n"
                f"2. Model '{model}' is available\n"
                f"Error details: {error_msg}"
            )
        
        return {
            "success": False,
            "product_name": product_name,
            "error": error_msg,
            "data": None
        }
