from fastapi import APIRouter, Depends, HTTPException, Request, Response
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi.responses import HTMLResponse
import hashlib

from app.db.database import SessionLocal
from app.models.notes import Note
from app.auth.auth_service import get_current_user_id
from app.utils.markdown_renderer import render_markdown_to_html

router = APIRouter(prefix="/render", tags=["Render"])


# =========================
# DB Dependency (ASYNC)
# =========================
async def get_db():
    async with SessionLocal() as session:
        yield session


# =========================
# SIMPLE IN-MEMORY CACHE
# =========================
render_cache = {}


# =========================
# RENDER NOTE (ETag + Accept + Cache)
# =========================
@router.get("/notes/{note_id}")
async def render_note(
    note_id: int,
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id)
):

    # =========================
    # GET NOTE
    # =========================
    result = await db.execute(
        select(Note).where(
            Note.id == note_id,
            Note.user_id == int(user_id),
            Note.is_deleted == False
        )
    )

    note = result.scalar_one_or_none()

    if not note:
        raise HTTPException(status_code=404, detail="Note not found")

    # =========================
    # CACHE KEY
    # =========================
    cache_key = f"{note_id}:{note.updated_at}" if hasattr(note, "updated_at") else str(note_id)

    # =========================
    # CACHE CHECK
    # =========================
    if cache_key in render_cache:
        html = render_cache[cache_key]
    else:
        html = render_markdown_to_html(note.description or "")
        render_cache[cache_key] = html

    # =========================
    # ETag
    # =========================
    etag = hashlib.md5(html.encode()).hexdigest()

    if request.headers.get("if-none-match") == etag:
        response.status_code = 304
        return

    response.headers["ETag"] = etag
    response.headers["Cache-Control"] = "public, max-age=60"

    # =========================
    # CONTENT NEGOTIATION
    # =========================
    accept = request.headers.get("accept", "application/json")

    # =========================
    # HTML RESPONSE
    # =========================
    if "text/html" in accept:
        return HTMLResponse(content=f"""
        <html>
            <head>
                <title>{note.title}</title>
                <style>
                    body {{
                        font-family: Arial, sans-serif;
                        margin: 40px;
                        line-height: 1.6;
                    }}
                    h1 {{
                        color: #333;
                    }}
                </style>
            </head>
            <body>
                <h1>{note.title}</h1>
                {html}
            </body>
        </html>
        """)

    # =========================
    # JSON RESPONSE (DEFAULT)
    # =========================
    return {
        "note_id": note.id,
        "title": note.title,
        "html": html
    }