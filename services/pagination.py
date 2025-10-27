from typing import Type, List

from pydantic import BaseModel
from sqlalchemy import func
from sqlmodel import select, SQLModel
from sqlmodel.ext.asyncio.session import AsyncSession

from schemas.pagination import PaginatedResponse


async def paginate(
    session: AsyncSession,
    model: Type[SQLModel],
    page: int,
    page_size: int,
) -> PaginatedResponse[BaseModel]:

    offset = (page - 1) * page_size

    total_len = await session.scalar(
        select(func.count()).select_from(model)
    )

    items_result = await session.execute(
        select(model).offset(offset).limit(page_size)
    )
    items_list: List[model] = items_result.scalars().all()
    total_pages = (total_len + page_size - 1) // page_size

    return PaginatedResponse[model](
        total=total_len,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
        items=items_list,
    )
