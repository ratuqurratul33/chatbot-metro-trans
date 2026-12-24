# Tanya MJT 🚌

Tanya MJT is a RAG-powered chatbot for Metro Jabar Trans riders in Greater Bandung. Ask in everyday language to find bus routes and stops, check fares and payment options, or look up service rules with links to available sources.

## Features

- Chat about fares, payment, bus corridors, feeders, stops, and service rules, with support for follow-up questions.
- Find direct trips or trips with one transfer using stop locations and stop order.
- Explore an interactive map of corridors K1–K6 and feeders FD1–FD2, and download corridor stop diagrams.
- Browse frequently asked questions, route images, and the customer service WhatsApp link.

## Tech Stack

- **Frontend** — HTML, CSS, JavaScript, and Leaflet for the web interface, plus a separate Streamlit interface.
- **Backend** — Python, `http.server`, and LangChain.
- **AI and search** — Google Gemini for embeddings, FAISS for document retrieval, and Gemini or Groq for answer generation.
- **Data** — CSV for the knowledge base, JSON for routes and stops, and SQLite for local API quota tracking.
- **Deployment** — Streamlit Community Cloud for the Streamlit interface.

## Project Purpose

Tanya MJT gives riders one place to look up service information and plan bus trips. For service questions, the chatbot retrieves relevant documents from a FAISS index and passes them to the language model as context. For trip questions, the route planner uses stop locations and the order in which each route serves them.

## Notes

- The [knowledge base](data/kb_mjt/README.md) and the FAISS index in `data/faiss_mjt_db/` are included in the repository.
- The interactive map uses route data from [Transport for Bandung](https://transportforbandung.org/peta/metro-jabar-trans) and an [OpenStreetMap](https://www.openstreetmap.org/copyright) basemap. Loading the basemap requires an internet connection.
- Fares and routes can change. Check the linked sources before travelling.
- Keep API keys in `.env` for local development or in **Secrets** on Streamlit Community Cloud.

## Preview

Start the web app and open [Tanya MJT locally](http://127.0.0.1:8501). Try asking **“Berapa tarif MJT untuk pelajar?”** (How much is the student fare?) or **“Dari UNPAD Jatinangor ke Istana Plaza naik apa?”** (Which bus should I take from UNPAD Jatinangor to Istana Plaza?).

## How to Build

### Local setup

Run these commands in PowerShell.

```powershell
git clone https://github.com/ratuqurratul33/chatbot-metro-trans.git
cd chatbot-metro-trans
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Add your Gemini API key to `.env`. To generate answers with Groq, also set `GROQ_API_KEY` and change `LLM_PROVIDER` to `groq`. Document embeddings still use Gemini.

```dotenv
GEMINI_API_KEY=your_gemini_api_key
LLM_PROVIDER=gemini
```

### Run the web app

The Python server serves both the web interface and the chatbot API.

```powershell
.\.venv\Scripts\python.exe app.py
```

Open [http://127.0.0.1:8501](http://127.0.0.1:8501).

### Run the Streamlit app

```powershell
.\.venv\Scripts\python.exe -m streamlit run legacy/streamlit/project_app.py --server.port 8502
```

Open [http://localhost:8502](http://localhost:8502).

### Rebuild the search index

Rebuild the FAISS index after changing the knowledge base or FAQ.

```powershell
.\.venv\Scripts\python.exe -m scripts.build_index
```

### Deploy to Streamlit Community Cloud

1. In [Streamlit Community Cloud](https://share.streamlit.io/), select **Create app** and choose the `main` branch of `ratuqurratul33/chatbot-metro-trans`.
2. Set **Main file path** to `legacy/streamlit/project_app.py`.
3. In **Advanced settings → Secrets**, enter the settings below with your own Gemini API key.

   ```toml
   GEMINI_API_KEY = "your_gemini_api_key"
   LLM_PROVIDER = "gemini"
   ```

4. Select **Deploy**. Once the app is live, send a test question to verify that the chatbot can respond.

