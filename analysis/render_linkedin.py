"""Render results/linkedin/*.svg to PNG and one carousel PDF.

Uses rsvg-convert when installed, otherwise CairoSVG + pypdf, for example:

    uv run --with cairosvg --with pypdf python -B analysis/render_linkedin.py
"""
import shutil
import subprocess
from pathlib import Path

DIR = Path(__file__).resolve().parent.parent / "results/linkedin"


def main():
    svgs = sorted(DIR.glob("*.svg"))
    pdf = DIR / "carousel.pdf"
    if shutil.which("rsvg-convert"):
        for s in svgs:
            subprocess.run(["rsvg-convert", "-o", s.with_suffix(".png"), s], check=True)
        subprocess.run(["rsvg-convert", "-f", "pdf", "-o", pdf, *svgs], check=True)
    else:
        import io
        import cairosvg
        from pypdf import PdfReader, PdfWriter
        writer = PdfWriter()
        for s in svgs:
            cairosvg.svg2png(url=str(s), write_to=str(s.with_suffix(".png")))
            writer.add_page(PdfReader(io.BytesIO(cairosvg.svg2pdf(url=str(s)))).pages[0])
        with open(pdf, "wb") as f:
            writer.write(f)
    print(f"{len(svgs)} PNG files and {pdf.name} in {DIR}")


if __name__ == "__main__":
    main()
