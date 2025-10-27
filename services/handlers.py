import logging
from functools import wraps
from typing import Callable, Any, Optional, Type

from fastapi import HTTPException

logger = logging.getLogger('root')


def handler_exceptions(exception_types: tuple[Type[Exception], ...], status_code: int = 500, detail: Optional[str] = ""):
    def decorator(func: Callable[..., Any]):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            try:
                return await func(*args, **kwargs)
            except exception_types as e:
                logger.error(f"Exception in {func.__name__}: {type(e)}: {e}")
                error_message = detail if detail else str(e)
                code = getattr(e, "status_code", status_code)
                if code < 100:
                    code = status_code
                raise HTTPException(status_code=code, detail=error_message)
        return wrapper
    return decorator
