"""
Convert EduPredict_Project_Report.docx to PDF using Microsoft Word COM.
Run with: .venv\Scripts\python.exe report/convert_to_pdf.py
"""
import sys
import os
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

REPORT_DIR = Path(__file__).parent
DOCX_PATH  = REPORT_DIR / "EduPredict_Project_Report.docx"
PDF_PATH   = REPORT_DIR / "EduPredict_Project_Report.pdf"

if not DOCX_PATH.exists():
    print(f"ERROR: DOCX not found at {DOCX_PATH}")
    sys.exit(1)

print(f"Input  : {DOCX_PATH}")
print(f"Output : {PDF_PATH}")
print("Converting via Microsoft Word COM (this preserves all formatting)...")

from docx2pdf import convert
convert(str(DOCX_PATH), str(PDF_PATH))

if PDF_PATH.exists():
    size_kb = PDF_PATH.stat().st_size / 1024
    print(f"[OK] PDF generated successfully: {PDF_PATH.name}  ({size_kb:.1f} KB)")
else:
    print("ERROR: PDF file was not created.")
    sys.exit(1)
