from fastapi import FastAPI

app = FastAPI(title="Link Checker")

@app.get("/health")
def health():
    return {"status": "ok"}