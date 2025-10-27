import logging

from fastapi import APIRouter, Form, UploadFile, File
from sqlmodel import select

import config
from schemas.exceptions import NotFoundException
from services.ai import load_audio_base64, send_to_gemini, send_to_gemini_chat
from services.crud import CRUDBase, crud_router_factory
from models.ai import Prompt
from schemas.ai import *
from services.db import SessionDep
from services.handlers import handler_exceptions
from services.utils import write_audio_file, get_sample_from_id

ai_router = APIRouter(prefix="/ai", tags=["ai"])

logger = logging.getLogger("root")


@handler_exceptions((NotFoundException), status_code=400, detail="Object not found")
@ai_router.post("/answer", response_model=AnswerSchema)
async def answer_prompt(session: SessionDep,
                        sample_id: int = Form(...),
                        exam_type: str = Form(...),
                        audio_file: UploadFile = File(...)):
    result = await session.execute(select(Prompt).where(Prompt.type == exam_type))
    prompt = result.scalar_one_or_none()

    if prompt is None:
        raise NotFoundException("Object not found")

    sample_obj = await get_sample_from_id(session, sample_id)

    local_prompt = prompt.content + sample_obj

    audio_path = await write_audio_file(audio_file)
    audio_b64 = load_audio_base64(audio_path)

    content = send_to_gemini(config.settings.GEMINI_API_KEY, audio_b64, local_prompt)
    context = local_prompt + "\n\n\nBEGINNING OF CHAT\n" + f"AI:{content}\n"
    return {"content": content, "context": context, "sample_id": sample_id}


@handler_exceptions((NotFoundException), status_code=400, detail="Object not found")
@ai_router.post("/question")
async def question_prompt(session: SessionDep,
                        context: str):
    content = send_to_gemini_chat(config.settings.GEMINI_API_KEY, context)
    local_context = context + f"\nAI: {content}\n"
    return {"content": content, "context": local_context}


prompt_crud = CRUDBase(Prompt)
prompt_router = crud_router_factory("prompt", PromptSchema, PromptCreate, PromptUpdate, prompt_crud)