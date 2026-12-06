from fastapi import FastAPI
from router import router as process_router
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173","http://localhost:5174", "http://localhost:8080"], 
    allow_methods=["*"],
    allow_headers=["*"],
    allow_credentials=True
)

app.include_router(process_router)
