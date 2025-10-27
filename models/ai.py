from sqlmodel import SQLModel, Field


class Prompt(SQLModel, table=True):
    id: int = Field(primary_key=True)
    content: str
    type: str = Field(unique=True, nullable=False)
