from datetime import datetime
from pydantic import BaseModel


class Token(BaseModel):
    access_token: str
    token_type: str


class LoginRequest(BaseModel):
    username: str
    password: str


class PasswordChangeRequest(BaseModel):
    current_password: str
    new_password: str


class SectionResponse(BaseModel):
    id: int
    key: str
    title: str
    body: str
    updated_at: datetime

    model_config = {"from_attributes": True}


class SectionUpdateRequest(BaseModel):
    title: str
    body: str
