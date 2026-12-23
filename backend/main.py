from fastapi import FastAPI
from routers import news, users, favorite, history
from fastapi.middleware.cors import CORSMiddleware
from utils.exception_handlers import register_exception_handlers

# CORS 浏览器向另外一个源的服务器发起了跨域 HTTP 请求（浏览器的安全机制，只允许同源请求）
# 同源的条件： 协议、域名、端口号
app = FastAPI()

register_exception_handlers(app)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 允许的源，开发阶段允许所有源，生产环境需要指定源 origin = ["http://localhost:", ""]
    allow_credentials=True,  #允许携带cookie 
    allow_methods=["*"],  # 允许的请求方法
    allow_headers=["*"],  # 允许的请求头
)


@app.get("/")
async def root():
    return {"message": "Hello World!"}

# 挂载/注册路由
app.include_router(news.router)
app.include_router(users.router)
app.include_router(favorite.router)
app.include_router(history.router)