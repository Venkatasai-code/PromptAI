import tempfile
import os
import uuid
import subprocess
import traceback
import imageio_ffmpeg

UPLOAD_DIR = os.path.join(tempfile.gettempdir(), "PromptAI_uploads")

from contextlib import asynccontextmanager

from fastapi import FastAPI, UploadFile, File, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from backend.prompt_engine import generate_text_prompt
from backend.image_engine import generate_image_prompt
from backend.video_engine import generate_video_prompt
from backend.unified_engine import generate_unified_prompt

from database.db import initialize_database, save_prompt, get_db_connection


# ==========================================
# DATABASE LIFESPAN
# ==========================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database()
    yield


# ==========================================
# FASTAPI APPLICATION
# ==========================================

app = FastAPI(
    title="PromptAI",
    description="AI-powered prompt generation platform",
    version="1.0.0",
    lifespan=lifespan
)


# ==========================================
# CORS CONFIGURATION
# ==========================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500",
        "http://127.0.0.1:8001",
        "http://localhost:8001",
        "https://promptai-1.onrender.com"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==========================================
# HOME ROUTE
# ==========================================

@app.get("/")
def home():
    return {
        "message": "Welcome to PromptAI!",
        "status": "Running successfully"
    }


# ==========================================
# HEALTH CHECK
# ==========================================

@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }
# ==========================================
# PROMPT HISTORY API
# ==========================================

@app.get("/prompt-history")
def get_prompt_history(limit: int = 50):

    limit = max(1, min(limit, 100))

    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                id,
                input_type,
                user_input,
                generated_prompt,
                category,
                prompt_length,
                created_at
            FROM prompt_history
            ORDER BY id DESC
            LIMIT ?
        """, (limit,))

        history = cursor.fetchall()

        return {
            "total": len(history),
            "history": [dict(record) for record in history]
        }

    finally:
        connection.close()

# ==========================================
# VIDEO TRIMMING FUNCTION
# ==========================================

def trim_video(input_path, output_path, start_time, end_time):

    if start_time < 0 or end_time <= start_time:
        raise ValueError("Invalid video trimming timestamps.")

    ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()

    command = [
        ffmpeg_path,
        "-y",
        "-ss", str(start_time),
        "-i", input_path,
        "-t", str(end_time - start_time),
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-crf", "23",
        "-c:a", "aac",
        "-b:a", "128k",
        "-movflags", "+faststart",
        output_path
    ]

    subprocess.run(
        command,
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE
    )


# ==========================================
# TEXT PROMPT REQUEST MODEL
# ==========================================

class PromptRequest(BaseModel):
    user_input: str
    category: str = "General"
    length: str = "Medium"
    extra_instructions: str = ""


# ==========================================
# UNIFIED TEXT REQUEST MODEL
# ==========================================

class UnifiedTextRequest(BaseModel):
    user_input: str
    category: str = "General"
    length: str = "Medium"
    extra_instructions: str = ""
    tone: str = "Professional"
    creativity: str = "Medium"
    detail_level: str = "Balanced"


# ==========================================
# UNIFIED TEXT PROMPT GENERATION
# ==========================================

@app.post("/generate-unified-text")
def generate_unified_text(request: UnifiedTextRequest):

    result = generate_unified_prompt(
        input_type="text",
        user_input=request.user_input,
        category=request.category,
        length=request.length,
        extra_instructions=request.extra_instructions
    )

    save_prompt(
        input_type="text",
        user_input=request.user_input,
        generated_prompt=result,
        category=request.category,
        prompt_length=request.length
    )

    return {
        "input_type": "text",
        "generated_prompt": result
    }


# ==========================================
# TEXT PROMPT GENERATION
# ==========================================

@app.post("/generate-text-prompt")
def generate_prompt(request: PromptRequest):

    result = generate_text_prompt(
        user_input=request.user_input,
        category=request.category,
        length=request.length,
        extra_instructions=request.extra_instructions
    )

    save_prompt(
        input_type="text",
        user_input=request.user_input,
        generated_prompt=result,
        category=request.category,
        prompt_length=request.length
    )

    return {
        "original_input": request.user_input,
        "category": request.category,
        "length": request.length,
        "generated_prompt": result
    }


# ==========================================
# UNIFIED IMAGE PROMPT GENERATION
# ==========================================

@app.post("/generate-unified-image")
async def generate_unified_image(
    file: UploadFile = File(...),
    mode: str = "recreation"
):

    allowed_extensions = {".jpg", ".jpeg", ".png", ".webp"}

    extension = os.path.splitext(file.filename or "")[1].lower()

    if extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail="Only JPG, JPEG, PNG and WEBP images are allowed."
        )

    image_data = await file.read()

    if not image_data:
        raise HTTPException(
            status_code=400,
            detail="The uploaded image is empty."
        )

    if len(image_data) > 10 * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail="Image size must not exceed 10 MB."
        )

    os.makedirs(UPLOAD_DIR, exist_ok=True)

    filename = f"{uuid.uuid4().hex}{extension}"
    image_path = os.path.join(UPLOAD_DIR, filename)

    try:
        with open(image_path, "wb") as image_file:
            image_file.write(image_data)

        result = generate_unified_prompt(
            input_type="image",
            image_path=image_path,
            image_mode=mode
        )

        save_prompt(
            input_type="image",
            user_input=f"Uploaded image: {file.filename}",
            generated_prompt=result,
            category=mode,
            prompt_length="N/A"
        )

        return {
            "input_type": "image",
            "mode": mode,
            "generated_prompt": result
        }

    except Exception as error:
        traceback.print_exc()

        raise HTTPException(
            status_code=500,
            detail="Unable to analyze the image. Please try again."
        ) from error

    finally:
        if os.path.exists(image_path):
            os.remove(image_path)


# ==========================================
# IMAGE PROMPT GENERATION
# ==========================================

@app.post("/generate-image-prompt")
async def generate_image(
    file: UploadFile = File(...),
    mode: str = "recreation"
):

    allowed_extensions = {".jpg", ".jpeg", ".png", ".webp"}
    allowed_modes = {"description", "recreation", "style"}

    extension = os.path.splitext(file.filename or "")[1].lower()

    if extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail="Only JPG, JPEG, PNG and WEBP images are allowed."
        )

    if mode not in allowed_modes:
        raise HTTPException(
            status_code=400,
            detail="Invalid image analysis mode."
        )

    image_data = await file.read()

    if not image_data:
        raise HTTPException(
            status_code=400,
            detail="The uploaded image is empty."
        )

    if len(image_data) > 10 * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail="Image size must not exceed 10 MB."
        )

    os.makedirs(UPLOAD_DIR, exist_ok=True)

    filename = f"{uuid.uuid4().hex}{extension}"
    image_path = os.path.join(UPLOAD_DIR, filename)

    try:
        with open(image_path, "wb") as image_file:
            image_file.write(image_data)

        generated_prompt = generate_image_prompt(image_path, mode)

        save_prompt(
            input_type="image",
            user_input=f"Uploaded image: {file.filename}",
            generated_prompt=generated_prompt,
            category=mode,
            prompt_length="N/A"
        )

        return {
            "filename": file.filename,
            "mode": mode,
            "generated_prompt": generated_prompt
        }

    except Exception as error:
        traceback.print_exc()

        raise HTTPException(
            status_code=500,
            detail="Unable to analyze the image. Please try again."
        ) from error

    finally:
        if os.path.exists(image_path):
            os.remove(image_path)


# ==========================================
# REUSABLE VIDEO PROCESSING FUNCTION
# ==========================================

async def process_uploaded_video(
    file: UploadFile,
    start_time: float = None,
    end_time: float = None
):

    allowed_extensions = {".mp4", ".mov", ".avi", ".webm", ".mkv"}

    extension = os.path.splitext(file.filename or "")[1].lower()

    if extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail="Unsupported video format."
        )

    if (start_time is None) != (end_time is None):
        raise HTTPException(
            status_code=400,
            detail="Both trimming timestamps are required."
        )

    if start_time is not None:
        if start_time < 0 or end_time <= start_time:
            raise HTTPException(
                status_code=400,
                detail="Invalid trimming timestamps."
            )

    video_data = await file.read()

    if not video_data:
        raise HTTPException(
            status_code=400,
            detail="The uploaded video is empty."
        )

    if len(video_data) > 100 * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail="Video size must not exceed 100 MB."
        )

    os.makedirs(UPLOAD_DIR, exist_ok=True)
    filename = f"{uuid.uuid4().hex}{extension}"

    video_path = os.path.join(UPLOAD_DIR, filename)

    trimmed_path = os.path.join(
    UPLOAD_DIR,
    f"{uuid.uuid4().hex}_trimmed.mp4"
    )

    try:
        with open(video_path, "wb") as video_file:
            video_file.write(video_data)

        analysis_path = video_path

        if start_time is not None:

            trim_video(
                video_path,
                trimmed_path,
                start_time,
                end_time
            )

            analysis_path = trimmed_path

        return video_path, trimmed_path, analysis_path

    except Exception:

        for path in [video_path, trimmed_path]:

            if os.path.exists(path):
                os.remove(path)

        raise


# ==========================================
# UNIFIED VIDEO PROMPT GENERATION
# ==========================================

@app.post("/generate-unified-video")
async def generate_unified_video(
    file: UploadFile = File(...),
    start_time: float = Form(None),
    end_time: float = Form(None)
):

    video_path = None
    trimmed_path = None

    try:

        video_path, trimmed_path, analysis_path = (
            await process_uploaded_video(
                file,
                start_time,
                end_time
            )
        )

        result = generate_unified_prompt(
            input_type="video",
            video_path=analysis_path
        )

        save_prompt(
            input_type="video",
            user_input=f"Uploaded video: {file.filename}",
            generated_prompt=result,
            category="General",
            prompt_length="N/A"
        )

        return {
            "input_type": "video",
            "start_time": start_time,
            "end_time": end_time,
            "generated_prompt": result
        }

    except HTTPException:
        raise

    except Exception as error:

        print("\n========== UNIFIED VIDEO ERROR ==========")
        traceback.print_exc()
        print("=========================================\n")

        raise HTTPException(
            status_code=500,
            detail="Unable to analyze the video. Please try again."
        ) from error

    finally:

        for path in [video_path, trimmed_path]:

            if path and os.path.exists(path):
                os.remove(path)


# ==========================================
# VIDEO PROMPT GENERATION
# ==========================================

@app.post("/generate-video-prompt")
async def generate_video(
    file: UploadFile = File(...),
    start_time: float = Form(None),
    end_time: float = Form(None)
):

    video_path = None
    trimmed_path = None

    try:

        video_path, trimmed_path, analysis_path = (
            await process_uploaded_video(
                file,
                start_time,
                end_time
            )
        )

        generated_prompt = generate_video_prompt(analysis_path)

        return {
            "filename": file.filename,
            "start_time": start_time,
            "end_time": end_time,
            "generated_prompt": generated_prompt
        }

    except HTTPException:
        raise

    except Exception as error:

        print("\n========== VIDEO GENERATION ERROR ==========")
        traceback.print_exc()
        print("============================================\n")

        raise HTTPException(
            status_code=500,
            detail="Unable to analyze the video. Please try again."
        ) from error

    finally:

        for path in [video_path, trimmed_path]:

            if path and os.path.exists(path):
                os.remove(path)
