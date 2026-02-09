from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Optional
from ai import fetch_product_info

app = FastAPI(
    title="PIMS No‑DB Prototype",
    description="Product Information Management System using Ollama AI",
    version="1.0.0"
)


class ProductInput(BaseModel):
    name: str = Field(..., min_length=1, description="Product name to get information for")


class ProductResponse(BaseModel):
    success: bool
    product_name: str
    data: Optional[dict] = None
    error: Optional[str] = None


@app.get("/")
def root():
    """Health check endpoint"""
    return {
        "message": "PIMS prototype without database running",
        "status": "active",
        "ai_provider": "Ollama Cloud"
    }


@app.post("/fetch-product", response_model=ProductResponse)
def get_product(data: ProductInput):
    """
    Fetch structured product information from Ollama AI.
    
    - **name**: Product name (e.g., "wireless mouse", "laptop", "smartphone")
    
    Returns structured JSON with:
    - title: Product title
    - short_description: Brief description
    - key_features: List of key features
    - estimated_price_range: Price estimate
    """
    if not data.name or not data.name.strip():
        raise HTTPException(status_code=400, detail="Product name cannot be empty")
    
    result = fetch_product_info(data.name.strip())
    
    if not result.get("success"):
        error = result.get('error', 'Unknown error')
        # Determine appropriate status code based on error type
        if "unauthorized" in error.lower() or "401" in error or "authentication" in error.lower():
            status_code = 401
        elif "not found" in error.lower() or "404" in error:
            status_code = 404
        else:
            status_code = 500
        
        raise HTTPException(
            status_code=status_code,
            detail={
                "error": "Failed to fetch product information",
                "message": error,
                "product_name": data.name.strip()
            }
        )
    
    return result


@app.get("/health")
def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "service": "PIMS No-DB",
        "ai_provider": "Ollama Cloud"
    }
