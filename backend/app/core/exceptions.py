"""
全局异常处理模块
统一处理 API 异常并返回标准错误响应
"""
from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from typing import Union


class APIException(Exception):
    """自定义 API 异常基类"""
    def __init__(
        self,
        message: str = "服务器内部错误",
        code: int = 500,
        status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail: Union[str, dict] = None
    ):
        self.message = message
        self.code = code
        self.status_code = status_code
        self.detail = detail
        super().__init__(self.message)


class NotFoundException(APIException):
    """资源不存在异常"""
    def __init__(self, message: str = "资源不存在", detail: str = None):
        super().__init__(
            message=message,
            code=404,
            status_code=status.HTTP_404_NOT_FOUND,
            detail=detail
        )


class ValidationException(APIException):
    """参数校验异常"""
    def __init__(self, message: str = "参数校验失败", detail: str = None):
        super().__init__(
            message=message,
            code=400,
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=detail
        )


class AuthenticationException(APIException):
    """认证异常"""
    def __init__(self, message: str = "认证失败", detail: str = None):
        super().__init__(
            message=message,
            code=401,
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail
        )


class BusinessException(APIException):
    """业务逻辑异常"""
    def __init__(self, message: str = "业务处理失败", detail: str = None):
        super().__init__(
            message=message,
            code=422,
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=detail
        )


# ========== 异常处理器 ==========

async def api_exception_handler(request: Request, exc: APIException):
    """处理自定义 API 异常"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "code": exc.code,
            "message": exc.message,
            "detail": exc.detail,
            "path": str(request.url.path)
        }
    )


async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """处理参数校验异常"""
    errors = []
    for error in exc.errors():
        errors.append({
            "field": ".".join(str(x) for x in error["loc"]),
            "message": error["msg"],
            "type": error["type"]
        })
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "code": 422,
            "message": "请求参数校验失败",
            "detail": errors,
            "path": str(request.url.path)
        }
    )


async def general_exception_handler(request: Request, exc: Exception):
    """处理通用异常"""
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "code": 500,
            "message": "服务器内部错误",
            "detail": str(exc) if isinstance(exc, Exception) else None,
            "path": str(request.url.path)
        }
    )
