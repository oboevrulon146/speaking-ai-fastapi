from pydantic import BaseModel


class PromptSchema(BaseModel):
    id: int
    content: str
    type: str

    class Config:
        orm_mode = True


class PromptCreate(BaseModel):
    content: str
    type: str

    class Config:
        orm_mode = True


class PromptUpdate(PromptCreate):
    pass


class AnswerSchema(BaseModel):
    content: str
    context: str
    sample_id: int


class AnswerCreate(BaseModel):
    sample_id: int
    exam_type: str