from fastapi import APIRouter, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from database import get_connection

router = APIRouter()
templates = Jinja2Templates(directory=".")


@router.get("/sample-library", response_class=HTMLResponse)
def sample_library(request: Request):
    user = request.session.get("user")
    if not user:
        return RedirectResponse("/login", 302)
    conn = get_connection()
    items = conn.execute("""
        SELECT sl.*, fm.fabric_name, fm.composition
        FROM sample_library sl
        LEFT JOIN fabric_master fm ON sl.fabric_id = fm.id
        ORDER BY sl.created_at DESC
    """).fetchall()
    fabrics = conn.execute("SELECT id, fabric_code, fabric_name FROM fabric_master WHERE active=1 ORDER BY fabric_code").fetchall()
    trims = conn.execute("SELECT id, trim_code, trim_name FROM trims_master WHERE active=1 ORDER BY trim_code").fetchall()
    conn.close()
    return templates.TemplateResponse("sample_library.html", {
        "request": request, "user": user, "items": items,
        "fabrics": fabrics, "trims": trims, "active": "sample-library"
    })


@router.post("/sample-library/add")
def sample_library_add(
    request: Request,
    style_code: str = Form(...),
    style_name: str = Form(...),
    category: str = Form(None),
    fabric_id: int = Form(None),
    trim_ids: str = Form(None),
    season: str = Form(None),
    status: str = Form("Active"),
    notes: str = Form(None),
):
    user = request.session.get("user")
    if not user:
        return RedirectResponse("/login", 302)
    conn = get_connection()
    try:
        conn.execute("""
            INSERT INTO sample_library (style_code, style_name, category, fabric_id,
                trim_ids, season, status, notes, created_by)
            VALUES (?,?,?,?,?,?,?,?,?)
        """, (style_code, style_name, category, fabric_id,
              trim_ids, season, status, notes, user.get("id")))
        conn.commit()
    except Exception:
        pass
    finally:
        conn.close()
    return RedirectResponse("/sample-library", status_code=303)
