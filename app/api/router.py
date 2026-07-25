from fastapi import APIRouter
from app.api.routes.auth import router as auth_router
from app.api.routes.users import router as users_router
from app.api.routes.messages import router as messages_router
from app.api.routes.mailboxes import router as mailboxes_router

router = APIRouter()

router.include_router(auth_router)
router.include_router(users_router)
router.include_router(messages_router)
router.include_router(mailboxes_router)