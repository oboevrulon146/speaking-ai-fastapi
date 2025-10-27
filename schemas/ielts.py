from typing import Optional

from pydantic import BaseModel


class FirstPartSchema(BaseModel):
    id: int
    duration: int
    content: str

    class Config:
        orm_mode = True


class FirstPartCreate(BaseModel):
    duration: int
    content: str

    class Config:
        orm_mode = True


class FirstPartUpdate(FirstPartCreate):
    pass


class SecondPartSchema(BaseModel):
    id: int
    duration: int
    content: str
    followup: str

    class Config:
        orm_mode = True


class SecondPartCreate(BaseModel):
    duration: int
    content: str
    followup: str

    class Config:
        orm_mode = True


class SecondPartUpdate(SecondPartCreate): pass


class ThirdPartSchema(BaseModel):
    id: int
    duration: int
    content: str

    class Config:
        orm_mode = True


class ThirdPartCreate(BaseModel):
    duration: int
    content: str

    class Config:
        orm_mode = True


class ThirdPartUpdate(ThirdPartCreate): pass


class SampleSchema(BaseModel):
    id: int
    first_parts: Optional[FirstPartSchema]
    second_parts: Optional[SecondPartSchema]
    third_parts: Optional[ThirdPartSchema]

    class Config:
        orm_mode = True



class SampleCreate(BaseModel):
    first_parts: int = 1
    second_parts: int = 1
    third_parts: int = 1

    class Config:
        orm_mode = True


class SampleUpdate(SampleCreate): pass
