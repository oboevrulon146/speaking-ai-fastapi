import logging

from starlette.exceptions import HTTPException

from models.ielts import FirstPart, SecondPart, \
    ThirdPart, Sample
from schemas.exceptions import NotFoundException
from services.crud import CRUDBase, crud_router_factory
from schemas.ielts import *
from services.db import SessionDep
from services.handlers import handler_exceptions

logger = logging.getLogger('root')

first_part_crud = CRUDBase(FirstPart)
first_part_router = crud_router_factory(
    "ielts/first-part", FirstPartSchema, FirstPartCreate, FirstPartUpdate,
    first_part_crud
)

second_part_crud = CRUDBase(SecondPart)
second_part_router = crud_router_factory(
    "ielts/second-part", SecondPartSchema, SecondPartCreate, SecondPartUpdate,
    second_part_crud
)

third_part_crud = CRUDBase(ThirdPart)
third_part_router = crud_router_factory(
    "ielts/third-part", ThirdPartSchema, ThirdPartCreate, ThirdPartUpdate,
    third_part_crud
)


class SampleCrud(CRUDBase):
    async def create(self, db: SessionDep, obj_in: SampleCreate):
        first = await db.get(FirstPart, obj_in.first_parts)
        second = await db.get(SecondPart, obj_in.second_parts)
        third = await db.get(ThirdPart, obj_in.third_parts)

        if not all([first, second, third]):
            raise HTTPException(status_code=400, detail="Invalid part IDs")

        obj = Sample(first_parts=first, second_parts=second, third_parts=third)
        db.add(obj)
        await db.commit()
        await db.refresh(obj)
        return obj

    @handler_exceptions((NotFoundException), status_code=400, detail="Object not found")
    async def update(self, db: SessionDep, id: int, obj_in: SampleUpdate):
        obj = await self.get(db, id)
        if obj is None:
            raise NotFoundException("Object not found")
        for field, value in obj_in.model_dump(exclude_unset=True).items():
            match field:
                case "first_parts":
                    result = await db.get(FirstPart, value)
                    if result is None:
                        raise NotFoundException("Object not found")
                case "second_parts":
                    result = await db.get(SecondPart, value)
                    if result is None:
                        raise NotFoundException("Object not found")
                case "third_parts":
                    result = await db.get(ThirdPart, value)
                    if result is None:
                        raise NotFoundException("Object not found")
            setattr(obj, field, result)
        db.add(obj)
        await db.commit()
        await db.refresh(obj)
        return obj


sample_router = crud_router_factory(
    "ielts/sample", SampleSchema, SampleCreate, SampleUpdate,
    SampleCrud(Sample)
)
