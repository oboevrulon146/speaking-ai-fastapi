from typing import Optional
from sqlmodel import SQLModel, Field, Relationship


class Sample(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    first_parts: Optional["FirstPart"] = Relationship(
        back_populates="sample", sa_relationship_kwargs={"uselist": False, "lazy": "joined"}
    )
    second_parts: Optional["SecondPart"] = Relationship(
        back_populates="sample", sa_relationship_kwargs={"uselist": False, "lazy": "joined"}
    )
    third_parts: Optional["ThirdPart"] = Relationship(
        back_populates="sample", sa_relationship_kwargs={"uselist": False, "lazy": "joined"}
    )


class FirstPart(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    duration: int
    content: str
    sample_id: Optional[int] = Field(default=None, foreign_key="sample.id")
    sample: Optional[Sample] = Relationship(back_populates="first_parts")


class SecondPart(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    duration: int
    content: str
    followup: str
    sample_id: Optional[int] = Field(default=None, foreign_key="sample.id")
    sample: Optional[Sample] = Relationship(back_populates="second_parts")


class ThirdPart(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    duration: int
    content: str
    sample_id: Optional[int] = Field(default=None, foreign_key="sample.id")
    sample: Optional[Sample] = Relationship(back_populates="third_parts")
