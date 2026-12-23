# Toutiao News

一个基于 FastAPI 与 Vue 3 的新闻资讯应用，包含新闻浏览、用户注册登录、收藏、浏览历史和 AI 问答等功能。

## 项目结构

```text
 toutiao_project/
 ├── backend/                 # FastAPI 服务、数据模型、接口和 SQL 初始化脚本
 │   ├── config/              # PostgreSQL 与 Redis 配置
 │   ├── routers/             # API 路由
 │   ├── database_postgresql.sql
 │   └── requirements.txt
 └── frontend/                # Vue 3 + Vite 前端
     ├── src/
     ├── package.json
     └── package-lock.json
```

## 技术栈

- 后端：Python、FastAPI、SQLAlchemy 2（异步）、Pydantic
- 数据库：PostgreSQL
- 缓存：Redis
- 前端：Vue 3、Vite、Vue Router、Pinia、Vant

## 环境要求

- Python 3.10 或更新版本
- Node.js 20.19+ 或 22.12+
- PostgreSQL
- Redis

## 启动后端

在仓库根目录执行：

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

先准备 PostgreSQL 数据库并导入 `backend/database_postgresql.sql`。SQL 文件开头包含建库提示；应用当前连接配置位于 `backend/config/db_conf.py`。按本机 PostgreSQL 用户、密码、主机、端口和数据库名调整连接 URL。Redis 默认连接 `localhost:6379`，配置位于 `backend/config/redis_conf.py`。

然后启动 API：

```powershell
uvicorn main:app --reload
```

后端默认地址为 <http://127.0.0.1:8000>，Swagger 文档为 <http://127.0.0.1:8000/docs>。

## 启动前端

另开终端，在仓库根目录执行：

```powershell
cd frontend
npm ci
npm run dev
```

Vite 开发服务器会将 `/api` 请求代理到 `http://127.0.0.1:8000`。生产构建命令：

```powershell
npm run build
```

## 相关文档

- [API 接口规范](backend/API接口规范文档.md)
- [后端设计说明](backend/项目后端设计说明文档.md)

## 依赖清单

- 后端 Python 依赖：[`backend/requirements.txt`](backend/requirements.txt)
- 前端依赖与锁文件：[`frontend/package.json`](frontend/package.json)、[`frontend/package-lock.json`](frontend/package-lock.json)
