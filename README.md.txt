# AI-First CRM – HCP Interaction Logging

AI-powered CRM system for pharmaceutical field representatives.

## Features

- AI-based interaction extraction
- Conversational form correction
- Next best action recommendation
- Compliance validation
- FastAPI + LangGraph backend
- React + Redux frontend

---

# Project Structure

```text
frontend/ → React + Redux + Vite
backend/ → FastAPI + LangGraph + Groq
```

---

# Backend Setup

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Backend runs on:

```text
http://127.0.0.1:8000
```

---

# Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Frontend runs on:

```text
http://localhost:5173
```

---

# Environment Variables

## Backend

Create:

```text
backend/.env
```

Add:

```env
GROQ_API_KEY=your_key
```

## Frontend

Create:

```text
frontend/.env
```

Add:

```env
VITE_API_URL=http://127.0.0.1:8000/api/v1
```