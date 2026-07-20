from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm

from app.modules.users.schemas import UserCreate, UserResponse, Token
from app.modules.users.service import UserService
from app.modules.users.dependencies import get_current_user
from app.modules.users.models import User
from app.dependencies import get_user_service
from app.core.security import create_access_token
from app.core.exceptions import AlreadyExistsError, InvalidCredentialsError


router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(data: UserCreate, service: Annotated[UserService, Depends(get_user_service)]):
    try:
        user = await service.register(data)
    except AlreadyExistsError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))
    return user


@router.post("/login", response_model=Token)
async def login(
        form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
        service: Annotated[UserService, Depends(get_user_service)],
):
    try:
        user = await service.authenticate(form_data.username, form_data.password)
    except InvalidCredentialsError as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e))

    access_token = create_access_token(data={"sub": user.email})
    return Token(access_token=access_token, token_type="bearer")


@router.get("/me", response_model=UserResponse)
async def get_my_profile(
        current_user: Annotated[User, Depends(get_current_user)]
):
    return current_user

