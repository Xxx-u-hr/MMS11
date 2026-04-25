from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import get_settings
from app.database import init_db
from app.routes import auth, organizations, projects, models, permissions

settings = get_settings()

# Initialize database
init_db()

# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    description="RESTful API for Model Management System (MMS)",
    version="1.0.0",
    docs_url="/docs",
    openapi_url="/openapi.json"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routes
app.include_router(auth.router)
app.include_router(organizations.router)
app.include_router(projects.router)
app.include_router(models.router)
app.include_router(permissions.router)

@app.get("/health")
def health_check():
    return {"status": "healthy", "message": "MMS Backend is running"}

@app.get("/")
def root():
    return {"message": "Welcome to MMS - Model Management System"}