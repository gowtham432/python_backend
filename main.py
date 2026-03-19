from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import engine
import models
from routers import auth, customers, rules, classify, export

# Create all tables on startup
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Smart Customer Segmentation API",
    description="Banking customer segmentation platform",
    version="1.0.0",
)

# CORS — allow Next.js frontend on port 3000
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(auth.router)
app.include_router(customers.router)
app.include_router(rules.router)
app.include_router(classify.router)
app.include_router(export.router)


@app.get("/")
def root():
    return {"message": "Smart Customer Segmentation API is running"}

@app.get("/health")
def health():
    return {"status": "ok"}