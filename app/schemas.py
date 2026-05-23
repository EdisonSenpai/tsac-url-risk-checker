from pydantic import BaseModel


class RegisterRequest(BaseModel):
    email: str
    password: str
    role: str = "user"


class AdminCreateUserRequest(BaseModel):
    email: str
    password: str
    role: str = "user"


class LoginRequest(BaseModel):
    email: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    id: int
    email: str
    role: str


class UrlCheckRequest(BaseModel):
    url: str


class UrlCheckResponse(BaseModel):
    url: str
    score: int
    classification: str
    reasons: list[str]


class UrlHistoryItem(BaseModel):
    id: int
    url: str
    score: int
    classification: str
    reasons: list[str]
    created_at: str


class AdminUrlHistoryItem(BaseModel):
    id: int
    user_id: int
    user_email: str
    url: str
    score: int
    classification: str
    reasons: list[str]
    created_at: str