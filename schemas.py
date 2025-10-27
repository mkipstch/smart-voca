# 2025-10-27 - Vocab Boost 서버 - Pydantic 스키마 v1.2
# 파일 위치: C:\dev\word\schemas.py
# (v1.2: Pydantic v2 경고 수정 orm_mode -> from_attributes)

from pydantic import BaseModel, EmailStr
from typing import List, Optional

# --- 단어 (Word) 스키마 ---
class WordBase(BaseModel):
    term: str
    definition: str

class WordCreate(WordBase):
    pass

class Word(WordBase):
    id: int
    wordbook_id: int

    class Config:
        from_attributes = True # 수정

# --- 단어장 (WordBook) 스키마 ---
class WordBookBase(BaseModel):
    title: str

class WordBookCreate(WordBookBase):
    pass

class WordBook(WordBookBase):
    id: int
    words: List[Word] = [] 

    class Config:
        from_attributes = True # 수정

# --- User 스키마 (신규 추가) ---
class UserBase(BaseModel):
    email: EmailStr 

class UserCreate(UserBase):
    password: str 

class User(UserBase):
    id: int
    wordbooks: List[WordBook] = [] 

    class Config:
        from_attributes = True # 수정

# --- Token 스키마 (신규 추가) ---
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None