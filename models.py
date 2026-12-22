from datetime import date
from decimal import Decimal

from sqlalchemy import Numeric
from sqlmodel import (
    Column, 
    Field, 
    SQLModel
)


class DcimRated(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    device_id: str = Field(max_length=255)
    site: str = Field(max_length=10)
    
    apparent_power: Decimal | None = Field(
        default=None, sa_column=Column(Numeric(20, 2), nullable=True)
    )
    input_current: Decimal | None = Field(
        default=None, sa_column=Column(Numeric(20, 2), nullable=True)
    )
    usage_date: date = Field(index=True)
