# 2025-10-27 - Vocab Boost 서버 - 인증 관리 모듈
# 파일 위치: C:\dev\word\auth.py
from passlib.context import CryptContext
from jose import JWTError, jwt
from datetime import datetime, timedelta
from typing import Optional

# --- 비밀번호 암호화 설정 ---
# bcrypt 알고리즘 사용
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# 비밀번호 검증
def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

# 비밀번호 해시 생성
def get_password_hash(password):
    return pwd_context.hash(password)

# --- JWT 토큰 설정 ---
# 이 SECRET_KEY는 외부에 노출되면 안 됩니다. (실제 배포 시 환경 변수로 관리)
SECRET_KEY = "super-secret-key-for-vocab-boost" 
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 # 토큰 만료 시간 (60분)

# 액세스 토큰 생성
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

# 토큰 검증 및 디코딩 (토큰에서 사용자 이메일 추출)
def decode_token(token: str) -> Optional[str]:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        # "sub" (subject) 키에 사용자 이메일(username)이 저장되어 있다고 가정
        username: str = payload.get("sub")
        if username is None:
            return None
        return username
    except JWTError:
        return None