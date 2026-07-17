import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.sqlalchemy import SQLAlchemyInstrumentor
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter

from app.core.config import settings
from app.infrastructure.database import engine
from app.presentation.api import projects, agents, tasks
from app.presentation.websocket import router as websocket_router

# Setup OpenTelemetry
provider = TracerProvider()
processor = BatchSpanProcessor(ConsoleSpanExporter())
provider.add_span_processor(processor)
trace.set_tracer_provider(provider)

# Instrument SQLAlchemy
SQLAlchemyInstrumentor().instrument(engine=engine)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Forge AI Backend Starting...")
    yield
    logger.info("Forge AI Backend Shutting Down...")

app = FastAPI(title=settings.PROJECT_NAME, lifespan=lifespan)

# Instrument FastAPI
FastAPIInstrumentor.instrument_app(app)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:13030",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:13030",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health_check():
    return {"status": "ok", "service": "Forge AI Backend"}

from app.presentation.api import auth, projects, workspaces, agents, memory, analytics

app.include_router(auth.router, prefix="/api/v1/auth", tags=["auth"])
app.include_router(projects.router, prefix="/api/v1/projects", tags=["projects"])
app.include_router(workspaces.router, prefix="/api/v1/workspaces", tags=["workspaces"])
app.include_router(agents.router, prefix="/api/v1")
app.include_router(memory.router, prefix="/api/v1")
app.include_router(analytics.router, prefix="/api/v1")
app.include_router(tasks.router, prefix="/api/v1/tasks", tags=["tasks"])
app.include_router(websocket_router)
