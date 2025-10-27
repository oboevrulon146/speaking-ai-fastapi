import logging
from typing import Generic, TypeVar, Type

from fastapi import APIRouter
from pydantic import BaseModel
from sqlmodel import select
from starlette.exceptions import HTTPException

from schemas.exceptions import NotFoundException
from services.db import SessionDep
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlalchemy.future import select

from services.handlers import handler_exceptions

logger = logging.getLogger('root')

ModelType = TypeVar("ModelType")
CreateSchemaType = TypeVar("CreateSchemaType", bound=BaseModel)
UpdateSchemaType = TypeVar("UpdateSchemaType", bound=BaseModel)


class CRUDBase(Generic[ModelType, CreateSchemaType, UpdateSchemaType]):
    def __init__(self, model: Type[ModelType]):
        self.model = model

    @handler_exceptions((NotFoundException), status_code=404, detail="Object not found")
    async def get(self, db: AsyncSession, id: int):
        result = (await db.execute(select(self.model).where(self.model.id == id))).scalar_one_or_none()
        if result is None:
            raise NotFoundException("Object not found")
        return result

    async def get_all(self, db: AsyncSession):
        result = await db.execute(select(self.model))
        return result.scalars().all()

    async def create(self, db: AsyncSession, obj_in: CreateSchemaType):
        obj = self.model(**obj_in.model_dump())
        db.add(obj)
        await db.commit()
        await db.refresh(obj)
        return obj

    @handler_exceptions((NotFoundException), status_code=404, detail="Object not found")
    async def update(self, db: AsyncSession, id: int, obj_in: UpdateSchemaType):
        obj = (await self.get(db, id)).scalar_one_or_none()
        if obj is None:
            raise NotFoundException("Object not found")
        for field, value in obj_in.model_dump(exclude_unset=True).items():
            setattr(obj, field, value)
        db.add(obj)
        await db.commit()
        await db.refresh(obj)
        return obj

    @handler_exceptions((NotFoundException), status_code=404, detail="Object not found")
    async def delete(self, db: AsyncSession, id: int):
        obj = (await self.get(db, id)).scalar_one_or_none()
        if obj is None:
            raise NotFoundException(f"Object not found")
        await db.delete(obj)
        await db.commit()
        return obj


def crud_router_factory(
        model_name: str,
        schema,
        schema_create,
        schema_update,
        crud_instance,
):
    router = APIRouter(prefix=f"/{model_name}", tags=[model_name])

    @router.get("/", response_model=list[schema])
    async def get_all(db: SessionDep):
        objs = await crud_instance.get_all(db)
        return list(objs)

    @router.get("/{item_id}", response_model=schema)
    async def get_one(item_id: int, db: SessionDep):
        obj = await crud_instance.get(db, item_id)
        if not obj:
            raise HTTPException(status_code=404, detail="Not found")
        return obj

    @router.post("/", response_model=schema)
    async def create(item: schema_create, db: SessionDep):
        return await crud_instance.create(db, item)

    @router.put("/{item_id}", response_model=schema)
    async def update(item_id: int, item: schema_update, db: SessionDep):
        return await crud_instance.update(db, item_id, item)

    @router.delete("/{item_id}", response_model=schema)
    async def delete(item_id: int, db: SessionDep):
        return await crud_instance.delete(db, item_id)

    return router
