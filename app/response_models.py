from typing import Literal

from pydantic import BaseModel


class SQLResponse(BaseModel):

    status: Literal[
        "success",
        "clarification",
        "rejected"
    ]

    sql: str
    reason: str