# 📚 Storybook Studio – AI-Powered Children's Book Creator

**Storybook Studio** is an AI-powered children's storybook creation platform that transforms creative ideas into personalized stories. It allows users to generate stories with AI, explore illustrations, and export their creations as PDF books.

🌐 **Live Demo:** https://storytellerai1.netlify.app
      Demo Password: Mahi@12

📦 **GitHub Repository:** https://github.com/zozo-sri/storybook_studio_jovac

---

## ✨ Features

- **AI Story Generation:** Create personalized children's stories using AI.
- **Multiple AI Providers:** Supports Groq and OpenAI provider configurations.
- **Story Illustrations:** Generate and manage illustrations for storybooks.
- **PDF Export:** Export completed storybooks as PDF files.
- **Book Library:** View and manage previously generated books.
- **AI Provider Testing:** Test the configured AI provider.
- **Offline Mode:** Supports the project's offline functionality without requiring AI consent.
- **Child-Friendly Experience:** Designed around creative storytelling and age-appropriate content.

## 🛠️ Tech Stack

| Component | Technologies |
|---|---|
| Frontend | React.js, Vite, CSS |
| Backend | Python, FastAPI |
| AI Integration | Groq API, OpenAI API |
| Data Storage | SQLite |
| PDF Generation | ReportLab |
| Image Processing | Pillow |
| API Communication | HTTPX |
| Deployment | Netlify (frontend) |

## 🏗️ Project Architecture

The project follows a frontend-backend architecture.

1. **Frontend:** React provides the user interface and communicates with backend API endpoints.
2. **Backend:** FastAPI handles story generation, AI integration, book management, and PDF exports.
3. **AI Layer:** Groq or OpenAI processes story-generation requests.
4. **Storage Layer:** SQLite stores book-related data.
5. **Export Layer:** ReportLab generates downloadable PDF storybooks.

## 📁 Project Structure

```text
storybook_studio_jovac/
│
├── storybook-studio-groq/
│   ├── backend/
│   │   ├── main.py
│   │   ├── ai_config.py
│   │   ├── catalog.py
│   │   ├── illustration.py
│   │   ├── models.py
│   │   ├── pdf_export.py
│   │   ├── storage.py
│   │   └── story.py
│   │
│   ├── frontend/
│   │   ├── src/
│   │   │   ├── main.jsx
│   │   │   └── styles.css
│   │   ├── dist/
│   │   ├── package.json
│   │   └── vite.config.js
│   │
│   ├── tests/
│   ├── .env.example
│   ├── .gitignore
│   ├── requirements.txt
│   └── README.md
│
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/zozo-sri/storybook_studio_jovac.git
cd storybook_studio_jovac/storybook-studio-groq
```

### 2. Backend Setup

Create and activate a virtual environment:

```bash
python -m venv venv
```

For Windows:

```bash
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a `.env` file using `.env.example` as a reference.

```env
AI_PROVIDER=groq

GROQ_API_KEY=your_groq_api_key
GROQ_TEXT_MODEL=openai/gpt-oss-20b
GROQ_MODERATION_MODEL=openai/gpt-oss-safeguard-20b

OPENAI_API_KEY=
OPENAI_TEXT_MODEL=gpt-4o-mini
OPENAI_IMAGE_MODEL=gpt-image-1
OPENAI_MODERATION_MODEL=omni-moderation-latest
```

**Important:** Never upload your `.env` file or API keys to GitHub. Keep API credentials on the backend server.

### 4. Start the Backend

From the project root, run:

```bash
uvicorn backend.main:app --reload
```

The backend should be available at:

```text
http://127.0.0.1:8000
```

### 5. Frontend Setup

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Vite will display the local development URL in the terminal.

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/books` | Generate a storybook |
| POST | `/api/ai/test` | Test the AI provider |
| GET | `/api/options` | Retrieve available options |
| GET | `/api/books` | Retrieve saved books |
| GET | `/api/books/{id}` | Retrieve a specific book |
| GET | `/api/books/{id}/...` | Access book-related resources |
| DELETE | `/api/books/{id}` | Delete a book |

The exact image and PDF resource routes are defined by the backend implementation.

## 🚀 Deployment

### Frontend – Netlify

The frontend demo is deployed on Netlify.

**Live Website:** https://storytellerai1.netlify.app

### Backend – FastAPI

The FastAPI backend must run on a Python-compatible hosting platform. The frontend needs to communicate with the deployed backend API.

A production deployment also requires appropriate backend environment variables, persistent storage, and restricted CORS configuration.

**Note:** The Netlify frontend URL alone does not establish that the FastAPI backend is deployed or connected.

## 🔐 Security Considerations

- Store Groq and OpenAI API keys only in backend environment variables.
- Never expose secret API keys in frontend code.
- Use HTTPS for production communication.
- Restrict CORS to authorized frontend origins.
- Validate incoming API requests.
- Protect book-management and AI-generation endpoints with authentication before sharing a restricted demo.
- Apply rate limiting to prevent API abuse.
- Use persistent and appropriately protected storage for production data.

**Demo access:** Invite-only authentication and user-specific access controls must be implemented and tested before treating this application as a private demo.

## 🧪 Testing

The project includes tests for AI integration and application functionality.

Run the test suite from the project root:

```bash
pytest tests/ -v
```

## 🎯 Project Objective

The objective of Storybook Studio is to combine artificial intelligence with creative storytelling and make personalized children's book creation more accessible.

The project demonstrates practical implementation of:

- Full-stack web development
- REST API development using FastAPI
- Generative AI integration
- Environment-based API configuration
- Database management
- PDF generation
- Frontend-backend communication
- Application deployment

## 👩‍💻 Developed As

**JOVAC Project – GLA University**

Developed by 
**Mahi Srivastava
Manoj
Manish Saini
Manish Kumar**

---

*Turning imagination into stories, one page at a time.*
