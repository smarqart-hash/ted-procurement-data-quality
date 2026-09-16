"""Paper-Build: Markdown -> HTML -> PDF mit eingebetteten Figures.

Nutzt fpdf2 mit write_html() fuer saubere PDF-Generierung.
Figures werden an Section-Markern eingefuegt.
"""

import re
import subprocess
import sys
from pathlib import Path

import markdown
from fpdf import FPDF

PAPER_DIR = Path(__file__).parent
PROJECT_DIR = PAPER_DIR.parent
DRAFT = PAPER_DIR / "draft.md"
OUTPUT_PDF = PAPER_DIR / "draft.pdf"
FIGURES_DIR = PAPER_DIR / "figures"
FONTS_DIR = Path("C:/Windows/Fonts")

FIGURE_SCRIPTS = [
    FIGURES_DIR / "fig1_cascade_flowchart.py",
    FIGURES_DIR / "fig2_country_comparison.py",
    FIGURES_DIR / "fig3_sector_comparison.py",
    FIGURES_DIR / "fig4_ph_timeseries.py",
]

# Figure-Zuordnung: Section-Marker -> (Figure-ID, Dateiname, Caption)
FIGURE_MAP = {
    "4.2": ("F2", "fig2_country_comparison.png",
            "Figure 2: Placeholder prevalence by EU member state (CPV 45, construction, < 100 EUR threshold). "
            "Factor labels are relative to Germany; Spain is omitted because its < 100 EUR rate (6.5%) reflects "
            "framework-contract unit prices rather than the bimodal 0.01/1.00 EUR spike (1.6% at < 2 EUR)."),
    "4.3": ("F4", "fig4_ph_timeseries.png",
            "Figure 4: German placeholder rate over time, TED CPV 45 (2018-2023). "
            "The DOE series is not shown as a trend (ramp-up artifact of staggered eForms-DE adoption, Section 5.2)."),
    "4.4": ("F3", "fig3_sector_comparison.png",
            "Figure 3: Placeholder prevalence by CPV division (DOE 2023-2024)."),
    "4.5": ("F1", "fig1_cascade_flowchart.png",
            "Figure 1: Three pathways by which placeholder values (VALUE_EURO < 100 EUR) enter the "
            "analysis: unfiltered scoring (v1.1), filtered scoring (v1.2), and contract value as a "
            "matching covariate in the confounder analysis (CEM)."),
}


def generate_figures():
    """Generiert alle Figures via ihre Python-Scripts."""
    for script in FIGURE_SCRIPTS:
        if not script.exists():
            print(f"  SKIP {script.name} (nicht gefunden)")
            continue
        print(f"  Generiere {script.name}...")
        result = subprocess.run(
            [sys.executable, str(script)],
            cwd=str(PROJECT_DIR),
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            print(f"  WARNUNG: {script.name} fehlgeschlagen: {result.stderr[:200]}")
        else:
            print(f"  OK: {result.stdout.strip()}")


class AcademicPDF(FPDF):
    """PDF mit akademischem Layout (A4, Seitenzahlen, Unicode-Serif-Font)."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.add_font("TNR", "", str(FONTS_DIR / "times.ttf"))
        self.add_font("TNR", "B", str(FONTS_DIR / "timesbd.ttf"))
        self.add_font("TNR", "I", str(FONTS_DIR / "timesi.ttf"))
        self.add_font("TNR", "BI", str(FONTS_DIR / "timesbi.ttf"))

    def header(self):
        pass

    def footer(self):
        self.set_y(-15)
        self.set_font("TNR", "", 9)
        self.set_text_color(128)
        self.cell(0, 10, f"{self.page_no()}", align="C")


def sanitize_html_for_fpdf(html: str) -> str:
    """Bereinigt HTML fuer fpdf2-Kompatibilitaet."""
    # fpdf2 kann keine verschachtelten Tags in <td> — Tabellen vereinfachen
    # Ersetze <strong>/<em>/<code> innerhalb von <td>/<th> durch reinen Text
    def strip_inner_tags(match):
        content = match.group(1)
        # Entferne alle inneren HTML-Tags, behalte Text
        clean = re.sub(r'<[^>]+>', '', content)
        return clean

    # Finde <td>...</td> und <th>...</th> und bereinige innere Tags.
    # WICHTIG: (?:\s[^>]*)? statt [^>]* — sonst matcht <th[^>]*> faelschlich
    # auch <thead> (th + "ead" als [^>]*) und frisst <thead>/<tr> mit weg.
    # align="left": fpdf2-Tabellenzellen ohne align werden im Blocksatz gesetzt (breite
    # Wortluecken in schmalen Spalten); Kopfzellen bleiben zentriert (fpdf2-Default).
    html = re.sub(r'<td(?:\s[^>]*)?>(.*?)</td>', lambda m: f'<td align="left">{strip_inner_tags(m)}</td>', html, flags=re.DOTALL)
    html = re.sub(r'<th(?:\s[^>]*)?>(.*?)</th>', lambda m: f'<th>{strip_inner_tags(m)}</th>', html, flags=re.DOTALL)

    # fpdf2 mag kein <hr>
    html = re.sub(r'<hr\s*/?>', '', html)

    return html


def md_to_html_clean(md_text: str) -> str:
    """Konvertiert Markdown zu sauberem HTML fuer fpdf2."""
    extensions = ["tables", "md_in_html"]
    html = markdown.markdown(md_text, extensions=extensions)
    html = sanitize_html_for_fpdf(html)
    return html


def split_by_sections(md_text: str) -> list[dict]:
    """Teilt Markdown in Abschnitte auf, um Figures gezielt einzufuegen."""
    lines = md_text.split("\n")
    sections = []
    current = {"id": "preamble", "lines": []}

    for line in lines:
        match = re.match(r'^#{1,4}\s+(\d+(?:\.\d+)?)\b', line)
        if match:
            if current["lines"]:
                sections.append(current)
            current = {"id": match.group(1), "lines": [line]}
        else:
            current["lines"].append(line)

    if current["lines"]:
        sections.append(current)

    return sections


def build_pdf(md_text: str, output_path: Path):
    """Baut PDF aus Markdown mit eingebetteten Figures."""
    pdf = AcademicPDF(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=25)
    pdf.set_margins(25, 20, 25)
    pdf.add_page()
    pdf.set_font("TNR", "", 11)

    sections = split_by_sections(md_text)

    for section in sections:
        section_id = section["id"]
        section_md = "\n".join(section["lines"])
        section_html = md_to_html_clean(section_md)

        try:
            # fpdf2 2.8.x: Tabellenzellen ohne eigenes Style erben den zuletzt aktiven
            # Font-Style des Textstroms (z.B. <em>Notes:</em> vor der Tabelle -> ganze
            # Tabelle kursiv). Daher vor jeder <table> den Font explizit zuruecksetzen.
            # Zusaetzlich an </table> splitten, um vor und nach jeder Tabelle einen
            # Abstand zu setzen (write_html klebt die Kopfzeile sonst an den Absatz).
            for piece in re.split(r"(?=<table>)|(?<=</table>)", section_html):
                if not piece.strip():
                    continue
                pdf.set_font("TNR", "", 11)
                is_table = piece.lstrip().startswith("<table>")
                if is_table:
                    pdf.ln(2)
                pdf.write_html(piece)
                if is_table:
                    pdf.ln(2)
        except Exception as e:
            print(f"  HTML-Warnung in Section {section_id}: {str(e)[:100]}")
            # Fallback: Plain-Text rendern
            if pdf.page == 0:
                pdf.add_page()
            pdf.set_font("TNR", "", 11)
            pdf.set_x(25)
            for line in section["lines"]:
                stripped = line.strip()
                if not stripped:
                    pdf.ln(3)
                    continue
                # Markdown-Formatierung entfernen
                clean = re.sub(r'[#*_`|]', '', stripped)
                if clean.strip():
                    try:
                        pdf.multi_cell(w=0, h=6, text=clean)
                    except Exception:
                        pass

        # Figure einfuegen falls fuer diese Section definiert
        if section_id in FIGURE_MAP:
            fig_id, fig_file, caption = FIGURE_MAP[section_id]
            fig_path = FIGURES_DIR / fig_file
            if fig_path.exists():
                pdf.ln(5)
                img_w = 160 if fig_id == "F1" else 150  # F1: volle Textbreite (Lesbarkeit)
                x_offset = (210 - img_w) / 2
                pdf.image(str(fig_path), x=x_offset, w=img_w)
                pdf.ln(3)
                pdf.set_font("TNR", "I", 9)
                pdf.set_text_color(80)
                pdf.multi_cell(0, 5, f"{fig_id}. {caption}", align="C")
                pdf.set_text_color(0)
                pdf.set_font("TNR", "", 11)
                pdf.ln(5)
                print(f"  Figure {fig_id} eingefuegt nach Section {section_id}")

    pdf.output(str(output_path))


def main():
    print("=== Paper Build: MD -> PDF ===\n")

    print("1. Figures generieren...")
    generate_figures()

    print("\n2. Markdown lesen...")
    md_text = DRAFT.read_text(encoding="utf-8")
    print(f"   {len(md_text):,} Zeichen gelesen")

    # HTML-Preview generieren (fuer Browser)
    print("\n3. HTML-Preview generieren...")
    html_body = md_to_html_clean(md_text)
    css = ""
    css_file = PAPER_DIR / "academic.css"
    if css_file.exists():
        css = css_file.read_text(encoding="utf-8")
    html_doc = f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{css}</style></head><body>{html_body}</body></html>'
    html_path = PAPER_DIR / "draft.html"
    html_path.write_text(html_doc, encoding="utf-8")
    print(f"   HTML gespeichert: {html_path}")

    print("\n4. PDF generieren...")
    build_pdf(md_text, OUTPUT_PDF)
    size_mb = OUTPUT_PDF.stat().st_size / 1024 / 1024
    print(f"   PDF gespeichert: {OUTPUT_PDF} ({size_mb:.1f} MB)")

    print("\n=== Fertig ===")


if __name__ == "__main__":
    main()
