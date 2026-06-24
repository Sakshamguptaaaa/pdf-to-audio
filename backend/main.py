from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import pdfplumber
import edge_tts
import asyncio
from pydub import AudioSegment
from google import genai
import os
import json
import uuid
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

os.makedirs("temp", exist_ok=True)
os.makedirs("output", exist_ok=True)

BG_MUSIC_PATH = "ambient.mp3"

@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Must be a PDF file")

    file_path = f"temp/{file.filename}"
    with open(file_path, "wb") as f:
        f.write(await file.read())

    text = ""
    try:
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                extracted = page.extract_text()
                if extracted:
                    text += extracted + "\n\n"
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"PDF extraction failed: {str(e)}")

    if not text.strip():
        raise HTTPException(status_code=400, detail="No readable text found in PDF.")
    
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise HTTPException(status_code=500, detail="GEMINI_API_KEY not found in backend/.env")

    client = genai.Client(api_key=api_key)

    prompt = f"""
    Analyze the following text extracted from a PDF. 
    Identify the logical chapters or major sections. 
    Return a JSON array of objects, where each object has:
    - "title": The title of the chapter/section
    - "content": The actual text content belonging to this chapter.
    
    Ensure the JSON is valid and do not include any markdown formatting or extra text outside the JSON array.
    
    Text:
    {text[:20000]} # Limiting to 20000 chars for API limits in this demo
    """

    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
        )
        
        raw_text = response.text.strip()
        if raw_text.startswith("```json"):
            raw_text = raw_text[7:-3].strip()
        elif raw_text.startswith("```"):
            raw_text = raw_text[3:-3].strip()
            
        chapters = json.loads(raw_text)
        return {"chapters": chapters}
    except Exception as e:
        print(f"Gemini Error: {e}")
        return {"chapters": [{"title": "Chapter 1", "content": text}]}

@app.post("/generate")
async def generate_audiobook(chapters: str = Form(...)):
    import ast
    try:
        chapters_data = json.loads(chapters)
    except:
        chapters_data = ast.literal_eval(chapters)

    job_id = str(uuid.uuid4())
    combined_audio = AudioSegment.silent(duration=100) # start empty

    for idx, chapter in enumerate(chapters_data):
        title = chapter.get("title", f"Chapter {idx+1}")
        content = f"{title}. \n\n {chapter.get('content', '')}"
        
        temp_tts_path = f"temp/{job_id}_ch{idx}.mp3"
        communicate = edge_tts.Communicate(content, "en-US-AriaNeural", rate="+0%")
        await communicate.save(temp_tts_path)
        
        chapter_audio = AudioSegment.from_mp3(temp_tts_path)
        combined_audio += chapter_audio
        combined_audio += AudioSegment.silent(duration=2000) # 2 seconds pause between chapters

    if os.path.exists(BG_MUSIC_PATH):
        bg_music = AudioSegment.from_mp3(BG_MUSIC_PATH)
        bg_loop = bg_music * (int(len(combined_audio) / len(bg_music)) + 1)
        bg_loop = bg_loop[:len(combined_audio)]
        bg_loop = bg_loop - 15 # Lower volume
        final_audio = bg_loop.overlay(combined_audio)
    else:
        final_audio = combined_audio

    output_file = f"output/audiobook_{job_id}.mp3"
    final_audio.export(output_file, format="mp3")

    return {"download_url": f"http://localhost:8000/download/{job_id}"}

@app.get("/download/{job_id}")
async def download_audiobook(job_id: str):
    file_path = f"output/audiobook_{job_id}.mp3"
    if os.path.exists(file_path):
        return FileResponse(file_path, media_type="audio/mpeg", filename="audiobook.mp3")
    raise HTTPException(status_code=404, detail="File not found")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
