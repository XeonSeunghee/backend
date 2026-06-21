"""초기 데이터 시드: admin 계정 + 포트폴리오 섹션 (PDF에서 추출)"""
import os
import sys
from pathlib import Path
from sqlalchemy.orm import Session
from .database import engine, Base, SessionLocal
from .models import Admin, PortfolioSection
from .auth import hash_password

PDF_PATH = Path(__file__).parent.parent.parent / "design" / "김이삭_이력서_AI엔지니어.pdf"


def extract_pdf_text(path: Path) -> str:
    try:
        from pypdf import PdfReader
        reader = PdfReader(str(path))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    except Exception as e:
        print(f"[seed] PDF 읽기 실패: {e}")
        return ""


DEFAULT_SECTIONS = {
    "about": {
        "title": "ABOUT",
        "body": (
            "AI 시스템 설계와 구현을 전문으로 하는 엔지니어입니다.\n"
            "벡터 오케스트레이션, 저지연 추론 최적화, 미션 크리티컬 애플리케이션을 위한 "
            "구조화된 출력 검증에 집중합니다.\n"
            "클래식 컴퓨터 과학과 신경망 패러다임의 교차점에서 일하며, "
            "'유틸리타리안 인텔리전스' 철학 — 최소 엔트로피·최대 효율로 복잡한 문제를 해결합니다."
        ),
    },
    "career": {
        "title": "CAREER",
        "body": (
            "2022 — PRESENT | Lead AI Architect @ NeuralFlow\n"
            "엔터프라이즈급 지식 검색을 위한 RAG 기반 아키텍처 선도.\n"
            "멀티홉 추론 체인으로 금융 보고서 환각률 94% 감소.\n\n"
            "2020 — 2022 | Senior ML Engineer @ NexusLabs\n"
            "엣지 디바이스용 컴퓨터 비전 모델 최적화.\n"
            "자율 로봇 실시간 객체 감지 지연 40ms 단축."
        ),
    },
    "impact": {
        "title": "IMPACT",
        "body": (
            "Token Efficiency: -40%\n"
            "프롬프트 직렬화·캐싱 레이어 최적화로 운영 비용 절감.\n\n"
            "Inference Time: 12ms\n"
            "실시간 자연어 분류 시스템 p99 레이턴시.\n\n"
            "Scaling Capacity: 10M+ daily requests\n"
            "오케스트레이션 클러스터 배포로 처리."
        ),
    },
    "skills": {
        "title": "SKILLS",
        "body": (
            "Neural Ops: PyTorch / JAX, HuggingFace Hub, LangChain / LlamaIndex, Weights & Biases\n"
            "Infrastructure: Docker / K8s, NVIDIA CUDA, AWS SageMaker, Terraform / IaC\n"
            "Data Eng: Pinecone / Milvus, Apache Spark, Snowflake / SQL, GraphQL\n"
            "Languages: Python (Expert), Rust (Systems), TypeScript, C++ (Sim)"
        ),
    },
    "contact": {
        "title": "CONTACT",
        "body": (
            "Email: isaac.kim@system.io\n"
            "GitHub: github.com/isaackim_ai\n"
            "LinkedIn: linkedin.com/in/isaackim\n\n"
            "건축 논의, 연구 파트너십, 고성능 엔지니어링 역할 제안을 환영합니다."
        ),
    },
}


def seed(db: Session) -> None:
    # --- Admin 계정 ---
    if not db.query(Admin).filter(Admin.username == "admin").first():
        db.add(Admin(username="admin", hashed_password=hash_password("admin1234")))
        print("[seed] admin 계정 생성 완료")

    # --- PDF 텍스트 추출 후 about·career에 반영 ---
    pdf_text = extract_pdf_text(PDF_PATH) if PDF_PATH.exists() else ""
    if pdf_text:
        print(f"[seed] PDF 추출 완료 ({len(pdf_text)}자)")
        # PDF 원문을 about 섹션에 첨부
        DEFAULT_SECTIONS["about"]["body"] += f"\n\n[이력서 원문]\n{pdf_text[:2000]}"

    # --- 포트폴리오 섹션 ---
    for key, data in DEFAULT_SECTIONS.items():
        if not db.query(PortfolioSection).filter(PortfolioSection.key == key).first():
            db.add(PortfolioSection(key=key, title=data["title"], body=data["body"]))
            print(f"[seed] 섹션 '{key}' 생성")

    db.commit()


def run():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed(db)
    finally:
        db.close()


if __name__ == "__main__":
    run()
