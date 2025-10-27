# 2025-10-27 - Vocab Boost 서버 - 메인 앱 v2.0
# 파일 위치: C:\dev\word\main.py
# (v2.0: 사용자 인증(JWT) 및 보안 API 적용)

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
# --- 인증 관련 import (추가) ---
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List

import models
import schemas
import auth # auth.py import
from database import engine, Base, get_db

# --- OAuth2 설정 (추가) ---
# 클라이언트가 토큰을 얻기 위해 요청할 주소 (로그인 주소)
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

# FastAPI 앱 인스턴스
app = FastAPI(title="Vocab Boost API v2.0 (Auth)")

# CORS 미들웨어 (이전과 동일)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -- 앱 시작 시 DB 테이블 생성 --
@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        # User 테이블 등이 추가되었으므로 metadata를 다시 생성
        await conn.run_sync(Base.metadata.create_all)

# --- 의존성 함수: DB에서 사용자 조회 (추가) ---
async def get_user_by_email(db: AsyncSession, email: str):
    result = await db.execute(select(models.User).where(models.User.email == email))
    return result.scalars().first()

# --- 의존성 함수: 현재 로그인한 사용자 식별 (추가) ---
async def get_current_user(
    token: str = Depends(oauth2_scheme), db: AsyncSession = Depends(get_db)
):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    email = auth.decode_token(token) # 토큰에서 이메일(username) 추출
    if email is None:
        raise credentials_exception
    user = await get_user_by_email(db, email=email)
    if user is None:
        raise credentials_exception
    return user # 현재 로그인된 사용자(models.User) 객체를 반환

# --- HTML 서빙 (이전과 동일) ---
@app.get("/", response_class=FileResponse, include_in_schema=False)
async def read_root_html():
    return FileResponse("./frontend/index.html")

# --- 인증 API 엔드포인트 ---

# [UA-01] 회원가입 (신규 추가)
@app.post("/users/", response_model=schemas.User, summary="[UA-01] 회원가입")
async def create_user(user: schemas.UserCreate, db: AsyncSession = Depends(get_db)):
    # 이메일 중복 확인
    db_user = await get_user_by_email(db, email=user.email)
    if db_user:
        raise HTTPException(status_code=400, detail="이미 등록된 이메일입니다.")
    
    # 비밀번호 해싱
    hashed_password = auth.get_password_hash(user.password)
    # 새 사용자 생성
    db_user = models.User(email=user.email, hashed_password=hashed_password)
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    return db_user

# [UA-01] 로그인 (토큰 발급) (신규 추가)
@app.post("/token", response_model=schemas.Token, summary="[UA-01] 로그인 (액세스 토큰 발급)")
async def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(), # 폼 데이터로 username(이메일), password 받음
    db: AsyncSession = Depends(get_db)
):
    # 1. 사용자 이메일(username)로 사용자 조회
    user = await get_user_by_email(db, email=form_data.username)
    
    # 2. 사용자가 없거나, 비밀번호가 틀리면 에러
    if not user or not auth.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="이메일 또는 비밀번호가 올바르지 않습니다.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # 3. 토큰 생성 (Subject="sub"에 이메일 저장)
    access_token = auth.create_access_token(
        data={"sub": user.email}
    )
    return {"access_token": access_token, "token_type": "bearer"}

# --- 단어장 API 엔드포인트 (보안 적용) ---

# [WM-01] "나의" 단어장 생성 (수정: 보안 적용)
@app.post("/wordbooks/", response_model=schemas.WordBook, summary="[WM-01] 새 단어장 생성 (인증 필요)")
async def create_wordbook(
    wordbook: schemas.WordBookCreate, 
    db: AsyncSession = Depends(get_db),
    # 현재 로그인한 사용자 정보를 가져옴 (보안 적용)
    current_user: models.User = Depends(get_current_user) 
):
    # Pydantic 모델을 SQLAlchemy 모델로 변환 + 소유자(owner_id) 지정
    db_wordbook = models.WordBook(title=wordbook.title, owner_id=current_user.id)
    db.add(db_wordbook)
    await db.commit()
    await db.refresh(db_wordbook)
    return db_wordbook

# [WM-01] "나의" 모든 단어장 조회 (수정: 보안 적용)
@app.get("/wordbooks/", response_model=List[schemas.WordBook], summary="[WM-01] 내 단어장 목록 조회 (인증 필요)")
async def read_wordbooks(
    db: AsyncSession = Depends(get_db),
    # 현재 로그인한 사용자 정보를 가져옴 (보안 적용)
    current_user: models.User = Depends(get_current_user)
):
    # 로그인한 사용자가 소유한(owner_id) 단어장만 조회
    result = await db.execute(
        select(models.WordBook).where(models.WordBook.owner_id == current_user.id)
    )
    wordbooks = result.scalars().all()
    return wordbooks

# [WM-02] 특정 단어장에 단어 추가 (수정: 보안 적용)
@app.post("/wordbooks/{wordbook_id}/words/", response_model=schemas.Word, summary="[WM-02] 단어장에 새 단어 추가 (인증 필요)")
async def create_word_for_wordbook(
    wordbook_id: int, 
    word: schemas.WordCreate, 
    db: AsyncSession = Depends(get_db),
    # 현재 로그인한 사용자 정보를 가져옴 (보안 적용)
    current_user: models.User = Depends(get_current_user)
):
    # 단어장 조회
    result = await db.execute(select(models.WordBook).where(models.WordBook.id == wordbook_id))
    db_wordbook = result.scalars().first()

    # 단어장이 없거나, 있어도 내 소유가 아니면 404
    if db_wordbook is None or db_wordbook.owner_id != current_user.id:
        raise HTTPException(status_code=404, detail="단어장을 찾을 수 없습니다.")

    db_word = models.Word(**word.dict(), wordbook_id=wordbook_id)
    db.add(db_word)
    await db.commit()
    await db.refresh(db_word)
    return db_word