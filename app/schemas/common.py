from typing import Literal

from pydantic import BaseModel


class ErrorDetails(BaseModel):
    code: int
    message: str


class ErrorResponse(BaseModel):
    success: Literal[False] = False
    error: ErrorDetails
