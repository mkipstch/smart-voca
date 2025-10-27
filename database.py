# 2025-10-27 - Vocab Boost 서버 - DB 설정
# 파일 위치: C:\dev\word\database.py
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, declarative_base

# 로컬 SQLite DB 파일 사용 (비동기)
DATABASE_URL = "sqlite+aiosqlite:///./vocab.db"

engine = create_async_engine(
    DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(
    autocommit=False, autoflush=False, bind=engine, class_=AsyncSession
)
Base = declarative_base()

# DB 세션 의존성 주입 함수
async def get_db():
    async with SessionLocal() as session:
        yield session
        