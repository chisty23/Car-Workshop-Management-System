"""
Master Script: Builds 40+ Page IEEE 830 SRS in DOCX, PDF, and Markdown.
"""
import os
import sys

def main():
    print("==========================================================")
    print(" GENERATING 40+ PAGE ENTERPRISE SOFTWARE REQUIREMENTS SPEC")
    print("==========================================================")
    
    import srs_data
    import srs_docx_builder
    import srs_pdf_builder
    import srs_md_builder
    import srs_html_builder

    target_docx = "Car_Workshop_System_SRS_Complete_v1.0.docx"
    target_pdf = "Car_Workshop_System_SRS_Complete_v1.0.pdf"
    target_md = "SRS_Document.md"
    target_html = "Car_Workshop_System_SRS_Complete_v1.0.html"

    print(f"[1/4] Building DOCX ({target_docx})...")
    docx_path = srs_docx_builder.build_docx(target_docx)
    print(f"      -> DOCX Complete: {docx_path}")

    print(f"[2/4] Building PDF ({target_pdf})...")
    pdf_path, story_len = srs_pdf_builder.build_pdf(target_pdf)
    print(f"      -> PDF Complete: {pdf_path}")

    print(f"[3/4] Building Markdown ({target_md})...")
    md_path = srs_md_builder.build_markdown(target_md)
    print(f"      -> MD Complete: {md_path}")

    print(f"[4/4] Building Print-Ready HTML ({target_html})...")
    html_path = srs_html_builder.build_html(target_html)
    print(f"      -> HTML Complete: {html_path}")

    print("==========================================================")
    print(f" SUCCESS! All 4 downloadable formats generated.")
    print("==========================================================")

if __name__ == "__main__":
    main()
