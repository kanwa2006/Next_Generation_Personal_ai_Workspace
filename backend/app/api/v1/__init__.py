from fastapi import APIRouter

from app.api.v1 import auth, ledger, memory, runs, system, workspace

router = APIRouter(prefix="/api/v1")
router.include_router(auth.router)
router.include_router(system.router)
router.include_router(workspace.router)
router.include_router(memory.router)
router.include_router(ledger.router)
router.include_router(runs.router)
