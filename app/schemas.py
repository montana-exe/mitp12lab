from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, Field

Role = Literal["client", "freelancer", "admin"]
ProjectStatus = Literal["open", "in_progress", "completed", "cancelled"]


class UserCreate(BaseModel):
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    full_name: str = Field(min_length=2, max_length=120)
    role: Role
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserPublic(BaseModel):
    id: int
    email: str
    full_name: str
    role: Role
    is_active: bool


class ProjectCreate(BaseModel):
    title: str = Field(min_length=3, max_length=160)
    description: str = Field(min_length=10, max_length=2000)
    budget: float = Field(ge=0)
    required_skill: str = Field(min_length=2, max_length=80)


class ProjectUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=3, max_length=160)
    description: Optional[str] = Field(default=None, min_length=10, max_length=2000)
    budget: Optional[float] = Field(default=None, ge=0)
    required_skill: Optional[str] = Field(default=None, min_length=2, max_length=80)
    status: Optional[ProjectStatus] = None


class ProposalCreate(BaseModel):
    cover_letter: str = Field(min_length=10, max_length=2000)
    bid_amount: float = Field(ge=0)
    estimated_days: int = Field(gt=0, le=365)


class ContractCreate(BaseModel):
    proposal_id: int = Field(gt=0)


class EscrowCreate(BaseModel):
    amount: float = Field(ge=0)


class ReviewCreate(BaseModel):
    rating: int = Field(ge=1, le=5)
    comment: str = Field(min_length=5, max_length=1000)
