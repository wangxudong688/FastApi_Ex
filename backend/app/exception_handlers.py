"""全局异常处理器 - 提供统一的错误响应格式"""

from fastapi import Request, status, HTTPException, RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import ValidationError


class AppException(Exception):
    """自定义应用异常基类"""
    
    def __init__(self, code: int = None, message: str = "未知错误", detail=None):
        self.code = code or status.HTTP_500_INTERNAL_SERVER_ERROR
        self.message = message
        self.detail = detail


class BusinessError(AppException):
    """业务逻辑异常"""
    
    def __init__(self, message: str = "业务错误", code: int = status.HTTP_400_BAD_REQUEST, detail=None):
        super().__init__(code=code, message=message, detail=detail)


def register_exception_handlers(app):
    """注册所有全局异常处理器"""
    
    # 1. 自定义应用异常处理器
    @app.exception_handler(AppException)
    async def app_exception_handler(request: Request, exc: AppException):
        return JSONResponse(
            status_code=exc.code,
            content={
                "code": exc.code,
                "message": exc.message,
                "detail": exc.detail or None
            },
            headers={"X-Error-Type": "AppException"}
        )

    # 2. HTTPException（FastAPI 内置）处理器 - 保留原有的 behavior
    @app.exception_handler(HTTPException)
    async def http_exception_handler(request: Request, exc: HTTPException):
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "code": exc.status_code,
                "message": exc.detail or "HTTP 错误",
                "detail": None
            }
        )

    # 3. Pydantic 验证异常处理器 - 提供友好的错误信息
    @app.exception_handler(ValidationError)
    async def validation_exception_handler(request: Request, exc: ValidationError):
        errors = []
        for error in exc.errors():
            field = ".".join(str(x) for x in error.get("loc", []))
            message = error.get("msg", "验证失败")
            errors.append(f"{field}: {message}")
        
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={
                "code": 422,
                "message": "请求数据验证错误",
                "detail": errors
            }
        )

    # 4. RequestValidationError（FastAPI）处理器 - 处理参数校验
    @app.exception_handler(RequestValidationError)
    async def request_validation_exception_handler(request: Request, exc: RequestValidationError):
        errors = []
        for error in exc.errors():
            field = ".".join(str(x) for x in error.get("loc", []) if not isinstance(x, int))
            message = error.get("msg", "验证失败")
            errors.append(f"{field}: {message}")
        
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={
                "code": 422,
                "message": "请求参数错误",
                "detail": errors
            }
        )

    # 5. 其他所有异常处理器 - 防止信息泄露
    @app.exception_handler(Exception)
    async def general_exception_handler(request: Request, exc: Exception):
        import logging
        logger = logging.getLogger(__name__)
        
        # 记录详细错误（服务器日志）
        logger.error(f"未处理的异常：{str(exc)}", exc_info=True)
        
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "code": 500,
                "message": "服务器内部错误，请稍后重试",
                "detail": None  # 不返回详细错误信息给客户端
            }
        )

    return app
