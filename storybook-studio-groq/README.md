# Storybook Studio

**Personalized Children's Book Creator — Python + React**

A complete, local single-user college project based on the supplied presentation. Enter a fictional hero nickname, age, interests, theme, moral value, outfit color, style and length. The system creates a story, extracts a visual scene for every chapter, creates illustrations, compiles an interactive book, saves it in SQLite and exports a printable PDF.

## 1. Quick start (Windows, no Node.js needed)

Prerequisite: Python 3.10–3.13 installed (select “Add Python to PATH” in the installer). Internet is required initially to install Python packages. The included **prebuilt React 18 frontend** is served by Python itself, so you do not need npm or Node.js for the normal demo.

1. Extract the ZIP. Open the `storybook-studio-groq` folder in VS Code.
2. Open **Terminal → New Terminal**. Ensure the terminal is in the folder containing `requirements.txt`.
3. Run these commands (Windows PowerShell or Command Prompt):

```powershell
py -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

4. Open **http://127.0.0.1:8000** in Chrome or Edge.
5. Enter a fictional nickname (e.g. Aarav), age 7, Space, Science, Kindness and 4 story pages. Select Offline demo or configure Groq and check adult consent, then click **Create my storybook**. Read the book, use the Previous/Next controls, download its PDF or find it in My library.
6. Press Ctrl+C in the terminal to stop the server. Restart with the third command; saved books remain available.

On macOS/Linux use `python3 -m venv .venv`, `.venv/bin/python -m pip install -r requirements.txt`, then `.venv/bin/python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000`.

If `py` is not recognized on Windows, try `python` in the first command. If port 8000 is occupied, choose another port and open that URL. No API key is required for the default demo.

## 2. Groq integration and automatic offline fallback (v3)

Groq is the default provider. The project uses its OpenAI-compatible HTTP chat endpoint with httpx; no OpenAI account, key, SDK or credits are required for Groq mode. The default story model is `openai/gpt-oss-20b` hosted by Groq, and the moderation model is `openai/gpt-oss-safeguard-20b`. Both are configurable.

### Configure from the VS Code terminal (no double-click required)

After extracting the ZIP and installing requirements, run:

```powershell
.venv\Scripts\python.exe configure_ai.py
```

Paste your Groq key (starts with `gsk_`) and press Enter. Input is hidden. The script saves it locally in `.env` and selects Groq automatically. Alternatively copy `.env.example` to `.env` and set `GROQ_API_KEY` directly. Never share this file or commit it to Git. Get/manage keys at https://console.groq.com/keys.

Start the server using the command in section 1. Open the website, under **03 Make it theirs**, and click **Test AI API**. A successful real request displays the provider (`groq`), returned model, response ID and token usage. This test checks text generation only; generating a book also checks moderation and printable layout.

- **Auto (AI + offline fallback):** attempts Groq text first; if unavailable or validation/moderation fails, generates an English book offline and displays the reason.
- **AI required (no text fallback):** proves the book text came from the selected provider. Errors are shown instead of substituting offline text. Also supports Spanish.
- **Offline demo:** Python story templates and illustrations; no API calls. Works without internet after dependencies are installed.

Groq mode uses Python Pillow illustrations, not AI-generated images. It never calls OpenAI's image or moderation endpoints. The story generation and safety classification are separate Groq requests, and either can hit Groq limits. Generated stories must be reviewed by an adult before sharing with children. The reader identifies Groq stories, the model, story-generation response ID and story-generation tokens (not including the separate moderation request). Offline fallback is clearly labeled. Check your actual Groq limits at https://console.groq.com/settings/limits. No quota limits are bypassed.

Optional legacy OpenAI provider: install `python -m pip install -r requirements-openai.txt` using the same Python environment as the server, then run `configure_ai.py` with an `sk-` key. This selects OpenAI; the old optional AI illustration feature becomes available. To return to Groq, run the script again with your Groq key or set `AI_PROVIDER=groq` in `.env`.

To preserve saved books, stop the previous server and copy its `data` folder into the new project. Do not copy the old frontend bundle. Configuration is loaded from the project `.env` on each request; refresh the website after changing it.

Official reference: https://console.groq.com/docs/openai and https://console.groq.com/docs/content-moderation. Live requests require your own key; the supplied tests use simulated HTTP responses. This remains a local single-user prototype.

## 3. Developer workflow (editable React source)

The ZIP includes both JSX/CSS source and a working prebuilt bundle. If you want to modify the UI, install Node.js 20+ (or a current supported version). In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Keep the Python server on port 8000. Open `http://127.0.0.1:5173`; Vite proxies `/api` to Python. Once you finish editing, run `npm run build` in the frontend folder, then restart Python to serve the updated `dist/`.

The provided prebuilt distribution uses React/React DOM 18.2.0 and Scheduler 0.23.0 with their MIT notices (`frontend/dist/THIRD_PARTY_LICENSES.txt`). It was bundled from locally available production modules with JSX transpilation because the npm registry was not accessible in the build environment. The normal Vite source build is supplied but `npm install`/`npm run build` could not be executed here. No downloaded package folders or secrets are included.

## 4. System architecture

```text
React UI (user profile, themes, preview, reader, library)
                 | JSON over HTTP
                 v
FastAPI + Pydantic (validation and orchestration)
                 |
                 v
Personalization -> age profile -> prompt / curated story engine
                 |
                 v
Story pages -> structured scene extraction
                 |
                 v
OpenAI Images API (optional) OR Pillow illustration engine (offline)
                 |
                 v
Book compilation -> SQLite (metadata, story and image bytes)
                 |
                 v
Digital reader + PDF generation (ReportLab)
```

This implements the architecture on presentation slides 5–8 with React replacing the suggested Streamlit/HTML frontend and SQLite added for the local library.

## 5. Source files

```text
storybook-studio-groq/
├── backend/
│   ├── main.py          # FastAPI routes and generation pipeline
│   ├── models.py        # Pydantic input validation
│   ├── catalog.py       # Themes, values, interest choices
│   ├── story.py         # Personalization, prompts, story logic, scenes
│   ├── illustration.py  # Pillow artwork and optional AI image generation
│   ├── storage.py       # SQLite persistence and deletion
│   └── pdf_export.py    # Print-ready PDF generation
├── frontend/
│   ├── src/main.jsx     # React interface, state, forms and reader
│   ├── src/styles.css   # Responsive design
│   ├── public/hero.png  # Example illustration drawn in Python
│   ├── dist/            # Prebuilt React app (served by FastAPI)
│   ├── package.json     # React/Vite dependencies
│   └── vite.config.js   # Local development proxy
├── tests/test_project.py
├── .env.example
├── requirements.txt
├── requirements-dev.txt
└── README.md
```

`data/books.sqlite3` is created automatically. No database installation is necessary.

## 6. REST API and database

Interactive Swagger API docs: http://127.0.0.1:8000/docs

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Health check |
| GET | `/api/options` | Form choices, AI provider and key availability |
| POST | `/api/ai/test` | Real text API connectivity test |
| POST | `/api/books` | Generate and save a book |
| GET | `/api/books` | List the local library |
| GET | `/api/books/{id}` | Read a saved book |
| GET | `/api/books/{id}/images/{page}` | PNG cover (0) or chapter illustration (1 onward) |
| GET | `/api/books/{id}/pdf` | Printable PDF |
| DELETE | `/api/books/{id}` | Delete a book and its images |

Example POST body:

```json
{"name":"Aarav","age":7,"theme":"Space","moral":"Kindness","interests":["Science"],"color":"Purple","style":"Paper cut","pages":4,"mode":"offline","language":"English","consent":false}
```

SQLite stores `books(id, payload, created)` and `images(book_id, page, content)`. Foreign keys cascade image deletion when the book is deleted.

## 7. Testing and demonstration

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

51 backend tests passed: the 40 original/hybrid tests and 11 new Groq tests using mocked HTTP responses for the actual adapter. Tests cover provider URL and authentication header, structured story responses, moderation, provenance, missing keys, quota/rate limits, invalid keys, service errors, offline operation, PDF export and storage. The updated frontend was transpiled and passed JavaScript syntax validation. Live Groq requests and the updated UI in a browser were not tested in this environment. Use Test AI API and AI required mode locally to confirm real access.

## 8. Academic explanation / viva

**Why Python?** Python orchestrates the entire pipeline: validating the request, personalizing the reading level, generating story text, extracting scenes, creating images, persisting books, and compiling PDFs.

**Why React?** React components manage form state, previews, library state, page navigation and asynchronous API calls without reloading the website.

**Where is NLP used?** The AI path uses a language-model prompt for personalized age-appropriate text and structured scene descriptions. The offline path uses rule-based text generation and scene metadata; it is not a trained NLP model.

**Why FastAPI?** It exposes JSON APIs, validates inputs with Pydantic, and automatically provides API documentation. **Why SQLite?** It persists books and illustrations without installing a separate database server. **Why ReportLab?** It compiles text and images into a cover, chapter pages, and an ending page.

## 9. Scope and child privacy

This is a local, single-user prototype intended for a parent/teacher or college demonstration, not a public production child-facing service. No sign-in, payment system or public hosting is included. The app collects only a fictional nickname (English letters), age and curated preferences, not photos, addresses or contact details. The local database is not encrypted. Keep the service bound to `127.0.0.1`; do not expose it to the internet without authentication, authorization, rate limits, data retention and privacy controls. Adult review is needed even after automated moderation. AI-mode preferences go to an external provider; deleting local books does not delete provider records. The offline scenes use stylized theme/beat-based pictures rather than a full semantic image model. PDF rendering uses Latin-script fonts (English and Spanish only).
