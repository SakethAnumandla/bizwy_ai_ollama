# Ultra‑Simple PIMS Prototype (No Database)

This version removes **all database usage** and uses **Ollama AI** for product information.

⚡ Flow:

1. User sends product name
2. FastAPI calls Ollama Cloud API directly using API key
3. AI generates structured product information
4. Response is returned instantly

No storage. No models. Pure **API → Ollama AI → Response**.

## Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Create `.env` file:**
   ```bash
   echo "OLLAMA_API_KEY=your_ollama_key_here" > .env
   echo "OLLAMA_BASE_URL=https://api.ollama.com/v1" >> .env
   echo "MODEL_NAME=llama3.2" >> .env
   ```
   Replace `your_ollama_key_here` with your actual Ollama Cloud API key.
   
   **For Local Ollama (no API key needed):**
   ```bash
   echo "USE_LOCAL_OLLAMA=true" >> .env
   echo "OLLAMA_BASE_URL=http://localhost:11434/v1" >> .env
   echo "MODEL_NAME=llama3.2" >> .env
   ```
   Then ensure Ollama is running locally: `ollama serve` or `ollama pull llama3.2`

3. **Run the app:**
   ```bash
   uvicorn main:app --reload
   ```

4. **Open Swagger UI:**
   ```
   http://127.0.0.1:8000/docs
   ```

## API Endpoints

- `GET /` - Health check
- `POST /fetch-product` - Get structured product information from Ollama AI
  - Body: `{"name": "product name here"}`
  - Returns: JSON with `title`, `short_description`, `key_features`, `estimated_price_range`

## Troubleshooting

### Authentication Error (401 Unauthorized)

If you get an "unauthorized" error:

1. **Verify your API key** - Check that `OLLAMA_API_KEY` in `.env` is correct
2. **Check API key permissions** - Ensure the key has access to the model you're using
3. **Try local Ollama** - Set `USE_LOCAL_OLLAMA=true` in `.env` and run Ollama locally
4. **Verify base URL** - Ensure `OLLAMA_BASE_URL` matches your Ollama service

### Using Local Ollama

1. Install Ollama: https://ollama.com/download
2. Pull a model: `ollama pull llama3.2`
3. Update `.env`:
   ```
   USE_LOCAL_OLLAMA=true
   OLLAMA_BASE_URL=http://localhost:11434/v1
   MODEL_NAME=llama3.2
   ```

## What This Prototype Demonstrates

✔ Direct API‑driven PIMS  
✔ No database dependency  
✔ Instant AI product enrichment  
✔ Clean minimal architecture  
✔ Support for both Ollama Cloud and Local Ollama
