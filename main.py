import os
import sqlite3
from datetime import datetime
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

app = FastAPI(title="Quick Note Application")

DB_FILE = "database.db"

def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            content TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

init_db()

class NoteCreate(BaseModel):
    content: str


@app.get("/", response_class=HTMLResponse)
async def read_index():
    """Serves the main frontend page."""
    template_path = os.path.join("templates", "index.html")
    if not os.path.exists(template_path):
        raise HTTPException(status_code=404, detail="Frontend template not found.")
    
    with open(template_path, "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

@app.get("/api/notes")
async def get_notes():
    """Retrieves all stored notes ordered by newest first."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT id, content, created_at FROM notes ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()
    
    notes = [{"id": r[0], "content": r[1], "created_at": r[2]} for r in rows]
    return notes

@app.post("/api/notes")
async def create_note(note: NoteCreate):
    """Saves a new note to the database."""
    if not note.content.strip():
        raise HTTPException(status_code=400, detail="Note content cannot be empty")
    
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO notes (content, created_at) VALUES (?, ?)",
        (note.content, timestamp)
    )
    conn.commit()
    conn.close()
    
    return {"message": "Note saved successfully"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)