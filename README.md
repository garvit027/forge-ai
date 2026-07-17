# Forge AI

Forge AI is a world-class multi-agent autonomous software engineering platform. It allows users to provide high-level software goals, which are autonomously broken down and executed by a team of specialized AI agents.

## Architecture

This project is built using:
- **Backend**: Python, FastAPI, PostgreSQL, Redis, Celery, LangGraph
- **Frontend**: React, Vite, CSS Modules, Framer Motion
- **Infrastructure**: Docker, Docker Compose

## Quick Start

1. Start all services using Docker Compose:
```bash
make init
```

2. Access the backend API docs:
`http://localhost:8000/docs`

3. The frontend needs to be started manually in development mode:
```bash
cd frontend
npm install
npm run dev
```

## Structure
- `/backend`: Core Python services, API, orchestration.
- `/frontend`: React application.
