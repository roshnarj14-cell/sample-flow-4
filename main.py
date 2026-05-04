import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware
from database import init_db
import auth, dashboard, styles, samples, qa, dispatch, brands, merchants, users, wash
import indent, wip, output, alerts, analytics
import fabric_master, trims_master, sample_library, api_masters, bom_api, bom_builder
# Use environment variable for secret key
SECRET_KEY = os.environ.get("SECRET_KEY", "sampleflow-plm-secret-2025-aquarelle")

app = FastAPI(title="SampleFlow Apparel PLM", description="Sample Lifecycle Tracking System")
app.add_middleware(SessionMiddleware, secret_key=SECRET_KEY)
static_dir = os.path.join(os.path.dirname(__file__), "static")
os.makedirs(static_dir, exist_ok=True)
app.mount("/static", StaticFiles(directory=static_dir), name="static")

@app.on_event("startup")
def startup():
    # Initialize database tables
    init_db()



for r in [auth, dashboard, styles, samples, qa, dispatch, brands, merchants, users, wash,
          indent, wip, output, alerts, analytics,
          fabric_master, trims_master, sample_library, api_masters, bom_api, bom_builder]:
    app.include_router(r.router)

@app.get("/")
def root():
    return RedirectResponse("/login", 302)

@app.get("/health")
def health():
    return {"status": "ok", "app": "SampleFlow PLM"}
