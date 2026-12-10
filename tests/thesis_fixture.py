"""A small Word thesis for the thesis-format tests: one clean version and one with known faults."""
from __future__ import annotations

import io
from pathlib import Path


def make_thesis(path: Path, faulty: bool = False) -> Path:
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt
    from PIL import Image

    doc = Document()
    s = doc.sections[0]
    s.page_width, s.page_height = Cm(21), Cm(29.7)
    s.top_margin = s.bottom_margin = Cm(2)
    s.left_margin, s.right_margin = Cm(2.5 if faulty else 3), Cm(2)
    normal = doc.styles["Normal"]
    normal.font.name = "Arial" if faulty else "Times New Roman"
    normal.element.rPr.rFonts.set(qn("w:ascii"), normal.font.name)
    normal.font.size = Pt(12 if faulty else 13)
    pf = normal.paragraph_format
    pf.line_spacing_rule = WD_LINE_SPACING.SINGLE if faulty else WD_LINE_SPACING.ONE_POINT_FIVE
    pf.first_line_indent = Cm(1)
    pf.alignment = WD_ALIGN_PARAGRAPH.LEFT if faulty else WD_ALIGN_PARAGRAPH.JUSTIFY

    # page number field in the footer
    para = s.footer.paragraphs[0]
    run = para.add_run()
    for tag, text in (("begin", None), (None, "PAGE"), ("end", None)):
        if tag:
            el = OxmlElement("w:fldChar")
            el.set(qn("w:fldCharType"), tag)
        else:
            el = OxmlElement("w:instrText")
            el.text = text
        run._r.append(el)

    doc.add_heading("CHƯƠNG 1. TỔNG QUAN", level=1)
    doc.add_heading("1.1. Định nghĩa", level=2)
    doc.add_paragraph("Viêm mũi xoang mạn tính là tình trạng viêm niêm mạc mũi và xoang kéo dài trên 12 tuần. " * 3)
    doc.add_heading("CHƯƠNG 3. KẾT QUẢ", level=1)
    doc.add_heading("3.1. Đặc điểm chung", level=2)
    if faulty:
        doc.add_heading("3.1.1.1.1. Mục quá sâu", level=3)
    doc.add_paragraph("Đặc điểm của đối tượng nghiên cứu được trình bày ở Bảng 3.1. " * 2)
    cap = "Bảng 3.1. Đặc điểm chung của đối tượng nghiên cứu"
    if not faulty:
        doc.add_paragraph(cap)
    t = doc.add_table(rows=2, cols=2)
    t.cell(0, 0).text, t.cell(0, 1).text = "Đặc điểm", "n (%)"
    t.cell(1, 0).text, t.cell(1, 1).text = "Nam", "97 (60,6)"
    if faulty:
        doc.add_paragraph(cap)
        doc.add_paragraph("Bảng 3.3. Bảng đánh số nhảy cóc")
        doc.add_table(rows=1, cols=1).cell(0, 0).text = "x"
    else:
        doc.add_paragraph("Kết quả theo dõi được minh hoạ ở Hình 3.1. " * 2)
    buf = io.BytesIO()
    Image.new("RGB", (200, 120), "white").save(buf, format="PNG")
    buf.seek(0)
    doc.add_paragraph().add_run().add_picture(buf, width=Cm(6))
    doc.add_paragraph("Hình 3.1. Tỷ lệ tái phát theo nhóm")
    doc.add_heading("TÀI LIỆU THAM KHẢO", level=1)
    vi = "1. Nguyễn Văn Bình (2020). Đặc điểm lâm sàng viêm mũi xoang mạn tính. Tạp chí Y học Việt Nam."
    en = "2. Fokkens WJ, Lund VJ, Hopkins C, et al. European Position Paper on Rhinosinusitis and Nasal Polyps 2020. Rhinology. 2020."
    for ref in ([en, vi] if faulty else [vi, en]):
        doc.add_paragraph(ref)
    path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(path))
    return path
