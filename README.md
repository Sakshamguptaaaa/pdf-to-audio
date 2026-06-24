# 🎧 AI Audiobook Generator

A modern, full-stack web application that instantly transforms any PDF document into a professional, studio-mixed audiobook. It uses state-of-the-art Neural AI voices, automatically detects logical chapters using Google Gemini, and elegantly mixes the generated speech with ambient background music.

## ✨ Features
* **Smart Chapter Detection:** Leverages Google's Gemini LLM to semantically analyze your PDF and identify logical chapter breaks.
* **Ultra-Realistic Voices:** Synthesizes audio using Microsoft Edge's Neural TTS (`edge-tts`) for incredibly natural, human-sounding narration.
* **Studio Mixing Pipeline:** Automatically generates a royalty-free ambient track, loops it to fit the narration, and mixes the audio with dynamic volume ducking using `pydub`.
* **Gorgeous UI:** A React-based frontend built with Vite, styled with Tailwind CSS, and featuring beautifully animated Shadcn UI components in a modern glassmorphism aesthetic.

## 🏗️ Architecture
This project is separated into two decoupled layers:

1. **Frontend (`/frontend`)** 
   * React + Vite
   * Tailwind CSS v3
   * Shadcn UI components
   * Lucide React Icons

2. **Backend (`/backend`)**
   * Python (FastAPI)
   * `pdfplumber` (for exact layout text extraction)
   * `google-genai` (for LLM context analysis)
   * `edge-tts` (for speech synthesis)
   * `pydub` (for mixing the audio pipeline)

## 🚀 Quick Start

### 1. Backend Setup
Navigate to the backend directory and install the requirements:
```bash
cd backend
pip install -r requirements.txt
```

**Set up your AI Key:**
1. Rename `backend/.env.example` to `.env`
2. Insert your free Gemini API key:
```env
GEMINI_API_KEY=your_gemini_api_key_here
```

Start the FastAPI server:
```bash
python main.py
```

### 2. Frontend Setup
Open a new terminal, navigate to the frontend, and install the NPM packages:
```bash
cd frontend
npm install
```

Start the Vite development server:
```bash
npm run dev
```

### 3. Generate!
Open your browser to `http://localhost:5173/`, drag and drop your PDF, and watch the AI instantly convert your document into an ambient audiobook.
