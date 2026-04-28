from fastapi import FastAPI

from app.api.router import apiRouter
from app.core.config import settings
from app.core.database import initDatabase

app = FastAPI(title=settings.appName)
app.include_router(apiRouter)


@app.on_event("startup")
def onStartup():
  initDatabase()


@app.get("/")
def getRoot():
  return {
    "code": 0,
    "message": "success",
    "data": {
      "name": settings.appName,
      "env": settings.appEnv,
      "docs": "/docs",
      "health": "/api/health",
    },
  }
