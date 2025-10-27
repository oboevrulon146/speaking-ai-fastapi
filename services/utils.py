from sqlmodel import select

from models.ielts import Sample
from schemas.exceptions import NotFoundException
from services.db import SessionDep


async def write_audio_file(audio_file: str):
    content = await audio_file.read()
    with open(f"static/{audio_file.filename}", "wb") as f:
        f.write(content)
    return f"static/{audio_file.filename}"


async def get_sample_from_id(session: SessionDep, sample_id: int):
    result = await session.execute(select(Sample).where(Sample.id == sample_id))
    sample_obj = result.scalar_one_or_none()

    if sample_obj is None:
        raise NotFoundException("Object not found")

    first_text = sample_obj.first_parts.content if sample_obj.first_parts else ""
    second_text = sample_obj.second_parts.content if sample_obj.second_parts else ""
    third_text = sample_obj.third_parts.content if sample_obj.third_parts else ""

    return f"\n FIRST PART: {first_text} \n SECOND PART: {second_text} \n THIRD PART: {third_text}"
