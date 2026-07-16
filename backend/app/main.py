"""FastAPI 主入口 - python backend/app/main.py 启动服务器"""
from fastapi import FastAPI

# ====== 导入配置、数据库和路由 ============  
from config import settings as cfg
from database import engine, Base, get_db
from routers.users_router import router


# ====== 创建应用实例 ========== 
app = FastAPI(title=cfg.PROJECT_NAME, version=cfg.VERSION)

# ====== 注册路由 ===========
app.include_router(router, prefix="/api")  

# ====== 初始化数据库表 ==========  
Base.metadata.create_all(bind=engine)


@app.get("/")
def root():
    return {"message": f"Welcome to {cfg.PROJECT_NAME}"}


@app.get("/health") 
def health_check():
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn  
    host = cfg.HOST or "127.0.0.1"
    port = int(cfg.PORT) if isinstance(cfg.PORT, (int,str)) else 8000
    
    print(f"""  
========================================🚀
Starting {cfg.PROJECT_NAME} v{cfg.VERSION} on http://{host}:{port}
========================================""")  
    
    uvicorn.run(app, host=host, port=int(port), reload=False)
