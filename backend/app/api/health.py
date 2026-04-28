from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.core.database import checkDatabaseConnection

router = APIRouter(tags=["health"])


@router.get("/health")
def getHealthStatus():
  isDatabaseReady, errorMessage = checkDatabaseConnection()

  if not isDatabaseReady:
    return JSONResponse(
      status_code=503,
      content={
        "code": 1,
        "message": "database connection failed",
        "data": {
          "service": "ok",
          "database": "failed",
          "detail": errorMessage,
        },
      },
    )

  return {
    "code": 0,
    "message": "success",
    "data": {
      "service": "ok",
      "database": "ok",
    },
  }
