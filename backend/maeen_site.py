"""Serve the MAEEN frontend and API from one origin for PC hosting."""

from pathlib import Path

from fastapi import Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

from main import app


FRONTEND = Path(__file__).resolve().parents[1] / "frontend"


class FrontendFiles(StaticFiles):
    async def get_response(self, path, scope):
        response = await super().get_response(path, scope)
        file = getattr(response, "path", None)
        if response.status_code == 200 and file and Path(file).suffix == ".html":
            html = Path(file).read_text(encoding="utf-8")
            html = html.replace(
                "</head>",
                "<script>window.MAEEN_API_URL=location.origin;</script></head>",
                1,
            )
            return HTMLResponse(html)
        return response


pages = FrontendFiles(directory=FRONTEND, html=True)


@app.middleware("http")
async def serve_landing(request: Request, call_next):
    if request.url.path == "/" and "text/html" in request.headers.get("accept", ""):
        return await pages.get_response("index.html", request.scope)
    return await call_next(request)


app.mount("/", pages, name="frontend")
