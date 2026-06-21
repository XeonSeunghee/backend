from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import PortfolioSection
from ..schemas import SectionResponse

router = APIRouter(prefix="/api/sections", tags=["sections"])


@router.get("", response_model=list[SectionResponse])
def get_all_sections(db: Session = Depends(get_db)):
    return db.query(PortfolioSection).order_by(PortfolioSection.id).all()


@router.get("/{key}", response_model=SectionResponse)
def get_section(key: str, db: Session = Depends(get_db)):
    section = db.query(PortfolioSection).filter(PortfolioSection.key == key).first()
    if not section:
        raise HTTPException(status_code=404, detail=f"섹션 '{key}' 없음")
    return section
