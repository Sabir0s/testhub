from pathlib import Path

from fastapi.responses import HTMLResponse

from app.main import app
from app.extra import router as extra_router

app.include_router(extra_router)

PAGE = Path(__file__).with_name("page.html")


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def home():
    return PAGE.read_text(encoding="utf-8")