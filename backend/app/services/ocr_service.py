"""OCR 服务：PaddleOCR-VL 拍照识别。

paddle 依赖较重且对 Python 版本敏感，未安装时自动降级为演示文本，
保证 API 全流程可跑通。安装方式见 README。
"""
import tempfile
from pathlib import Path

DEMO_TEXT = (
    "已知函数 f(x) = x^3 - 3x^2 + 2，求 f(x) 的单调递增区间。\n"
    "（演示文本：未安装 PaddleOCR-VL，上传真实图片后将自动启用识别）"
)

try:
    from paddleocr import PaddleOCR

    _ocr = PaddleOCR(use_angle_cls=True, lang="ch")
    AVAILABLE = True
except Exception:  # pragma: no cover
    _ocr = None
    AVAILABLE = False


class OCRService:
    """图片 → 文本。"""

    def __init__(self) -> None:
        self.available = AVAILABLE

    def recognize(self, image_bytes: bytes) -> dict:
        """识别图片内容，返回 {raw_text, demo}。"""
        if not self.available:
            return {"raw_text": DEMO_TEXT, "demo": True}

        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
            f.write(image_bytes)
            path = f.name
        try:
            result = _ocr.ocr(path, cls=True)
            lines = []
            for page in result or []:
                for item in page or []:
                    if item and len(item) >= 1:
                        lines.append(item[1][0])
            text = "\n".join(lines).strip() or "未识别到文字"
            return {"raw_text": text, "demo": False}
        finally:
            Path(path).unlink(missing_ok=True)


ocr_service = OCRService()
