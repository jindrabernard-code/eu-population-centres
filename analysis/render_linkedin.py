"""Render each carousel folder's SVG slides to PNG and one carousel PDF.

Folders default to the three carousels in results/; pass
other folders as arguments.

Uses rsvg-convert when installed, otherwise CairoSVG + pypdf, for example:

    uv run --with cairosvg --with pypdf python -B analysis/render_linkedin.py
"""
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT = ("results/linkedin", "results/linkedin-demography", "results/linkedin-convergence")


def render(folder):
    svgs = sorted(folder.glob("*.svg"))
    pdf = folder / "carousel.pdf"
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
    print(f"{len(svgs)} PNG files and {pdf.name} in {folder}")


def main():
    for d in sys.argv[1:] or DEFAULT:
        render(ROOT / d)


if __name__ == "__main__":
    main()
