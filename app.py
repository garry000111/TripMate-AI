from pathlib import Path
import traceback
import uvicorn
import nest_asyncio
nest_asyncio.apply()

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from backend import run_travel_agent, resume_travel_agent

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(
    title="TripMate AI",
    description="LangGraph Multi-Agent Travel Planner with FastAPI Frontend",
    version="1.0.0"
)


app.mount(
    "/static",
    StaticFiles(directory=str(BASE_DIR / "static")),
    name="static"
)


templates = Jinja2Templates(
    directory=str(BASE_DIR / "templates")
)


class TravelRequest(BaseModel):
    message: str
    thread_id: str | None = None


class ApprovalRequest(BaseModel):
    thread_id: str
    approved: bool
    feedback: str = ""


def error_response(message: str, status_code: int):
    return JSONResponse(
        status_code=status_code,
        content={"success": False, "error": message}
    )


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={}
    )


# Plain "def": FastAPI runs these in a worker thread, so the slow,
# blocking agent calls don't freeze the rest of the server.
@app.post("/api/travel")
def travel_planner(request_data: TravelRequest):
    try:
        user_message = request_data.message.strip()

        if not user_message:
            return error_response("Message cannot be empty.", 400)

        result = run_travel_agent(
            user_input=user_message,
            thread_id=request_data.thread_id
        )

        return {"success": True, **result}

    except Exception as e:
        traceback.print_exc()
        return error_response(str(e), 500)


@app.post("/api/travel/approve")
def approve_plan(request_data: ApprovalRequest):
    try:
        if not request_data.approved and not request_data.feedback.strip():
            return error_response("Describe the changes you want.", 400)

        result = resume_travel_agent(
            thread_id=request_data.thread_id,
            approved=request_data.approved,
            feedback=request_data.feedback
        )

        return {"success": True, **result}

    except Exception as e:
        traceback.print_exc()
        return error_response(str(e), 500)


@app.get("/health")
async def health_check():
    return {
        "status": "ok",
        "message": "AI Travel Planner API is running"
    }


@app.get("/favicon.ico")
async def favicon():
    return JSONResponse(content={})


if __name__ == "__main__":
    uvicorn.run(
        "app:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )