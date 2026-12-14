from fastapi import FastAPI

app = FastAPI(
    title="ColiTrace",
    description="Smart Delivery Management System",
)


@app.get("/health")
def health():
    return {"status": "ok"}