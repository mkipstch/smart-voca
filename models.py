# 2025-10-27 - Vocab Boost 서버 - DB 모델 v1.1
# 파일 위치: C:\dev\word\models.py
# (v1.1: User 모델 추가 및 WordBook에 owner_id 연결)

from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from database import Base

# --- User 모델 (신규 추가) ---
# (데이터 설계서에는 없었으나 UA-01 구현에 필수)
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False) # 로그인 ID
    hashed_password = Column(String, nullable=False) # 암호화된 비밀번호
    
    # '단어장'과의 관계 설정
    wordbooks = relationship("WordBook", back_populates="owner")


# 데이터 설계서의 '단어장' (WM-01) - (수정)
class WordBook(Base):
    __tablename__ = "wordbooks"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    
    # --- 수정된 부분 ---
    # 이 단어장의 소유자 ID
    owner_id = Column(Integer, ForeignKey("users.id"))
    owner = relationship("User", back_populates="wordbooks")
    # -------------------

    # '단어'와의 관계 설정
    words = relationship("Word", back_populates="owner_book")

# 데이터 설계서의 'words' (1.2 단어 관련 데이터 항목)
class Word(Base):
    __tablename__ = "words"
    id = Column(Integer, primary_key=True, index=True)
    term = Column(String, index=True) # 단어
    definition = Column(String)       # 뜻
    wordbook_id = Column(Integer, ForeignKey("wordbooks.id")) # 소속된 단어장 ID
    
    owner_book = relationship("WordBook", back_populates="words")