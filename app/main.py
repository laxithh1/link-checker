from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.checker import analyze_url

app = FastAPI(title="Link Checker")


class CheckRequest(BaseModel):
    url: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/check")
def check(request: CheckRequest):
    try:
        return analyze_url(request.url)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
