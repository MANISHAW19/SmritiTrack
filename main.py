from fastapi import FastAPI

app = FastAPI(title="SmritiTrack API", version="0.1")

@app.get("/")
def root():
    return {"message": "SmritiTrack backend is running 🚀"}
