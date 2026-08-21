"""ReportLab PDF 服务：按错题本导出错题集（支持中文）。

使用内置 CID 字体 STSong-Light，无需外部字体文件即可输出中文。
"""
import io
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.platypus import (
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

pdfmetrics.registerFont(UnicodeCIDFont("STSong-Light"))

_HEAD = ParagraphStyle(
    "Head", fontName="STSong-Light", fontSize=20, leading=28, alignment=TA_CENTER
)
_SUB = ParagraphStyle(
    "Sub", fontName="STSong-Light", fontSize=11, leading=16, textColor=colors.HexColor("#6E6E73"), alignment=TA_CENTER
)
_QT = ParagraphStyle(
    "Qt", fontName="STSong-Light", fontSize=12, leading=19, textColor=colors.HexColor("#1D1D1F")
)
_AT = ParagraphStyle(
    "At", fontName="STSong-Light", fontSize=11, leading=17, textColor=colors.HexColor("#6E6E73")
)
_META = ParagraphStyle(
    "Meta", fontName="STSong-Light", fontSize=9, leading=13, textColor=colors.HexColor("#AEAEB2")
)


def build_error_pdf(
    book_name: str,
    errors: list[dict],
    stats: dict | None = None,
) -> bytes:
    """生成错题集 PDF 字节流。errors: [{question, ai_analysis, subject, knowledge_point, review_count}]"""
    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf, pagesize=A4,
        leftMargin=18 * mm, rightMargin=18 * mm,
        topMargin=16 * mm, bottomMargin=16 * mm,
        title=f"Recall 错题集 · {book_name}",
    )

    story = [Paragraph(f"Recall 错题集 · {escape(book_name)}", _HEAD), Spacer(1, 4)]
    if stats:
        story.append(
            Paragraph(
                f"共 {stats.get('total', len(errors))} 题 · 待复习 {stats.get('pending', 0)} · "
                f"已掌握 {stats.get('mastered', 0)} · 导出时间见页脚",
                _SUB,
            )
        )
    story.append(Spacer(1, 10))

    for i, e in enumerate(errors, 1):
        table = Table(
            [
                [
                    Paragraph(
                        f"<b>题目 {i}</b>　{escape(e.get('subject', ''))} · {escape(e.get('knowledge_point', ''))}",
                        _META,
                    )
                ],
                [Paragraph(escape(e.get("question", "")), _QT)],
                [Paragraph(f"AI 解析：{escape(e.get('ai_analysis', '') or '（暂无解析）')}", _AT)],
            ],
            colWidths=[170 * mm],
        )
        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (0, 0), colors.HexColor("#F5F5F7")),
                    ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#E5E5EA")),
                    ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E5E5EA")),
                    ("LEFTPADDING", (0, 0), (-1, -1), 8),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                    ("TOPPADDING", (0, 0), (-1, -1), 6),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ]
            )
        )
        story.append(table)
        story.append(Spacer(1, 8))

    doc.build(story)
    return buf.getvalue()
