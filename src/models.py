from __future__ import annotations

from pydantic import BaseModel, Field, Literal, ConfigDict
from typing import Union

class BaseEvent(BaseModel):
    timestamp: str = Field(..., description="ISO 8601 timestamp of the event")
    path: str = Field(..., description="Request path")
    method: str = Field(..., description="HTTP method")
    kind: str = Field(..., description="Event kind discriminator")

    model_config = ConfigDict(extra="forbid")

class HttpOkEvent(BaseEvent):
    kind: Literal["ok"] = Field("ok", description="Successful HTTP event")
    status: Literal[200] = Field(200, description="HTTP status code")
    body: str | None = Field(None, description="Response body")

class HttpErrorEvent(BaseEvent):
    kind: Literal["error"] = Field("error", description="Error HTTP event")
    status: Literal[400, 401, 403, 404, 500] = Field(..., description="HTTP error status code")
    error_message: str = Field(..., description="Error message")

ApiEvent = Union[HttpOkEvent, HttpErrorEvent]
