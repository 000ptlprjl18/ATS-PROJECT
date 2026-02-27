from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
import os
import sqlite3

app = FastAPI()

# -----------------------------
# CORS (required for frontend)
# -----------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------
# Database (SQLite)
# -----------------------------
DB_NAME = "ats_database.db"

def get_db():
    return sqlite3.connect(DB_NAME)

# -----------------------------
# Test API
# -----------------------------
@app.get("/api/health")
def health_check():
    return {"status": "Backend running successfully"}

# -----------------------------
# Example Resume Upload API
# -----------------------------
@app.post("/api/upload-resume")
async def upload_resume(
    name: str = Form(...),
    file: UploadFile = File(...)
):
    os.makedirs("uploads", exist_ok=True)

    file_path = f"uploads/{file.filename}"
    with open(file_path, "wb") as f:
        f.write(await file.read())

    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO resumes (name, file_path) VALUES (?, ?)",
        (name, file_path)
    )
    conn.commit()
    conn.close()

    return JSONResponse(
        content={"message": "Resume uploaded successfully"}
    )

# -----------------------------
# Serve React Frontend (dist)
# -----------------------------
if os.path.exists("dist"):
    app.mount("/", StaticFiles(directory="dist", html=True), name="frontend")