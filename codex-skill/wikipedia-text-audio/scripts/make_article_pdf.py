import argparse
import html
from pathlib import Path

from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer


FONT_PATH = Path("/System/Library/Fonts/Supplemental/Arial Unicode.ttf")
FONT_NAME = "ArialUnicode"


def register_font() -> str:
    if FONT_PATH.exists():
        try:
            pdfmetrics.registerFont(TTFont(FONT_NAME, str(FONT_PATH)))
            return FONT_NAME
        except Exception:
            pass
    return "Helvetica"


def is_heading(line: str, index: int) -> bool:
    return index > 1 and line and not line.startswith("- ") and len(line) < 70


def build_pdf(txt_path: Path, pdf_path: Path) -> None:
    font = register_font()
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle("ArticleTitle", parent=styles["Title"], fontName=font, fontSize=20, leading=25, alignment=TA_LEFT, spaceAfter=8))
    styles.add(ParagraphStyle("Source", parent=styles["Normal"], fontName=font, fontSize=8, leading=11, textColor="#555555", spaceAfter=14))
    styles.add(ParagraphStyle("ArticleHeading", parent=styles["Heading2"], fontName=font, fontSize=14, leading=18, spaceBefore=12, spaceAfter=7))
    styles.add(ParagraphStyle("ArticleBody", parent=styles["BodyText"], fontName=font, fontSize=9.3, leading=13.2, spaceAfter=7))

    lines = txt_path.read_text(encoding="utf-8").splitlines()
    title = lines[0] if lines else txt_path.stem
    doc = SimpleDocTemplate(
        str(pdf_path),
        pagesize=A4,
        rightMargin=1.8 * cm,
        leftMargin=1.8 * cm,
        topMargin=1.6 * cm,
        bottomMargin=1.6 * cm,
        title=f"{title} - Wikipedia English Article Text",
        author="Wikipedia contributors",
    )
    story = []
    for index, line in enumerate(lines):
        text = html.escape(line)
        if index == 0:
            story.append(Paragraph(text, styles["ArticleTitle"]))
        elif index == 1:
            story.append(Paragraph(text, styles["Source"]))
        elif not line.strip():
            story.append(Spacer(1, 4))
        elif is_heading(line, index):
            story.append(Paragraph(text, styles["ArticleHeading"]))
        else:
            story.append(Paragraph(text, styles["ArticleBody"]))
    doc.build(story)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("txt_path")
    parser.add_argument("pdf_path")
    args = parser.parse_args()
    build_pdf(Path(args.txt_path), Path(args.pdf_path))


if __name__ == "__main__":
    main()
