from pathlib import Path

from fastapi.templating import Jinja2Templates

from app.csrf import contexto_csrf

templates = Jinja2Templates(
    directory=Path(__file__).resolve().parent / "templates",
    context_processors=[contexto_csrf],
)
