from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.core.ratelimit import FailureLimiter
from app.models.user import User
from app.schemas.auth import ChangePasswordRequest, LoginRequest, TokenResponse
from app.services import auth_service

router = APIRouter(prefix="/auth", tags=["auth"])

# Anti brute-force: 10 login falliti in 5 minuti dallo stesso IP bloccano ulteriori tentativi.
_login_failures = FailureLimiter(limit=10, window_seconds=300)


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, request: Request, db: Session = Depends(get_db)) -> TokenResponse:
    key = request.client.host if request.client else "unknown"
    if _login_failures.blocked(key):
        raise HTTPException(status_code=429, detail="Troppi tentativi falliti. Riprova tra qualche minuto.")
    try:
        token = auth_service.login(db, payload.username, payload.password)
    except HTTPException as exc:
        if exc.status_code == 401:
            _login_failures.fail(key)
        raise
    _login_failures.reset(key)
    return TokenResponse(access_token=token)


@router.post("/change-password", status_code=204)
def change_password(
    payload: ChangePasswordRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> None:
    auth_service.change_password(db, current_user, payload.old_password, payload.new_password)
