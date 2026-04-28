from fastapi import APIRouter

from app.api.generate import router as generateRouter
from app.api.health import router as healthRouter
from app.api.paper import router as paperRouter
from app.api.retrieve import router as retrieveRouter

apiRouter = APIRouter(prefix="/api")
apiRouter.include_router(generateRouter)
apiRouter.include_router(healthRouter)
apiRouter.include_router(paperRouter)
apiRouter.include_router(retrieveRouter)
