from fastapi import FastAPI
import webhook

app = FastAPI(title="Cookies Lareen Auto Reply Service")

app.include_router(webhook.router, prefix="/api")

@app.get("/")
def read_root():
    return {
        "status": "online",
        "business": "Cookies Lareen"
    }
