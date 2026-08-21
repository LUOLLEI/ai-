"""OCR 路由：上传图片 → PaddleOCR-VL 识别 → LLM 结构化。"""
from fastapi import APIRouter, File, HTTPException, UploadFile

from ..schemas import OcrOut
from ..services.llm import llm_service
from ..services.ocr_service import ocr_service

router = APIRouter(prefix="/api/ocr", tags=["OCR 识别"])


@router.post("/upload", response_model=OcrOut)
async def upload_image(file: UploadFile = File(...)):
    """接收图片，返回 {raw_text, structured, demo}。"""
    if file.content_type and not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="请上传图片文件")

    data = await file.read()
    if not data:
        raise HTTPException(status_code=400, detail="文件为空")

    r = ocr_service.recognize(data)
    structured = llm_service.structure_ocr(r["raw_text"])
    return OcrOut(
        raw_text=r["raw_text"],
        structured=structured,
        demo=r["demo"],
    )
