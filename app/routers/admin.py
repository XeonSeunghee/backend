from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Admin, PortfolioSection
from ..schemas import (
    Token, LoginRequest, PasswordChangeRequest,
    SectionResponse, SectionUpdateRequest
)
from ..auth import verify_password, hash_password, create_access_token, get_current_admin

router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.post("/login", response_model=Token)
def login(req: LoginRequest, db: Session = Depends(get_db)):
    admin = db.query(Admin).filter(Admin.username == req.username).first()
    if not admin or not verify_password(req.password, admin.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="아이디 또는 비밀번호 오류")
    token = create_access_token({"sub": admin.username})
    return {"access_token": token, "token_type": "bearer"}


@router.post("/change-password")
def change_password(
    req: PasswordChangeRequest,
    db: Session = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin),
):
    if not verify_password(req.current_password, current_admin.hashed_password):
        raise HTTPException(status_code=400, detail="현재 비밀번호가 올바르지 않습니다")
    current_admin.hashed_password = hash_password(req.new_password)
    db.commit()
    return {"message": "비밀번호 변경 완료"}


@router.get("/sections", response_model=list[SectionResponse])
def list_sections(
    db: Session = Depends(get_db),
    _: Admin = Depends(get_current_admin),
):
    return db.query(PortfolioSection).order_by(PortfolioSection.id).all()


@router.put("/sections/{key}", response_model=SectionResponse)
def update_section(
    key: str,
    req: SectionUpdateRequest,
    db: Session = Depends(get_db),
    _: Admin = Depends(get_current_admin),
):
    section = db.query(PortfolioSection).filter(PortfolioSection.key == key).first()
    if not section:
        raise HTTPException(status_code=404, detail=f"섹션 '{key}' 없음")
    section.title = req.title
    section.body = req.body
    db.commit()
    db.refresh(section)
    return section
