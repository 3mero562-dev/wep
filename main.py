from fastapi import FastAPI
import webhook
from database import Base, engine

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Cookies Lareen Auto Reply Service")

app.include_router(webhook.router, prefix="/api")

@app.get("/")
def read_root():
    return {
        "status": "online",
        "business": "Cookies Lareen"
    }