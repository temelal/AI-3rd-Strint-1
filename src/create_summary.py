import json
from pathlib import Path
from tempfile import NamedTemporaryFile

from pypdf import PdfReader, PdfWriter
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def main():
    root = Path(__file__).resolve().parents[1]
    data = json.loads((root / "docs/tables/analysis_results.json").read_text())
    k, r = data["kpi"], data["results"]
    body = ParagraphStyle("body", fontName="Helvetica", fontSize=10.3, leading=13.3,
                          spaceAfter=6, alignment=TA_LEFT)
    heading = ParagraphStyle("heading", parent=body, fontName="Helvetica-Bold", spaceBefore=6)
    title = ParagraphStyle("title", parent=heading, fontSize=16, leading=19)
    small = ParagraphStyle("small", parent=body, fontSize=8.3, leading=10.3)
    story = []

    def para(text, style=body):
        story.append(Paragraph(text, style))

    para("place laurier: investment committee summary", title)
    para("temel melal | 6414016 | 2026-12-07", small)
    para("growth looks promising, but delivery and approval problems need a plan before investing.", heading)
    numbers = [
        ["chiffres clés", "résultat", "source"],
        ["volume brut des ventes", f"{k['gmv']:,.0f} cad", "q1"],
        ["livraisons en retard", f"{data['late_rate']*100:.1f}%", "q12"],
        ["écart de note: à temps moins en retard", f"{data['on_time_score']-data['late_score']:.2f} étoiles", "q19"],
    ]
    tab = Table(numbers, colWidths=[278, 146, 58])
    tab.setStyle(TableStyle([
        ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTNAME", (0,1), (-1,-1), "Helvetica"),
        ("FONTSIZE", (0,0), (-1,-1), 9.5),
        ("LEADING", (0,0), (-1,-1), 12),
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#edf1f3")),
        ("LINEBELOW", (0,0), (-1,-1), .4, colors.HexColor("#c5cdd1")),
        ("TOPPADDING", (0,0), (-1,-1), 6),
        ("BOTTOMPADDING", (0,0), (-1,-1), 6),
    ]))
    story.extend([tab, Spacer(1, 5)])
    para("what the results say", heading)
    score = [
        ["area", "finding", "verdict"],
        ["growth", f"{data['growth_monthly']*100:.2f}% monthly growth after seasonal controls (q1)", "positive"],
        ["customers", f"promo repeat gap: {r['q7']['risk_difference']*100:.1f} points (q7)", "risk"],
        ["sellers", f"top two hold {data['top_two_seller_share']*100:.1f}% of gmv (q10)", "risk"],
        ["delivery", f"laurier is {abs(r['q14_adjusted']['effect']):.2f} days faster after region controls (q14)", "fixable"],
        ["approval", f"over 48 hours: {r['q16']['relative_risk']:.1f} times cancellation risk (q16)", "fixable"],
        ["payments", "credit effect small; bnpl has selection bias (q17-q18)", "neutral"],
        ["satisfaction", "furniture stays weak even when on time (q20)", "risk"],
    ]
    score_table = Table([[Paragraph(x, small) for x in row] for row in score], colWidths=[69, 355, 58])
    score_table.setStyle(TableStyle([
        ("VALIGN", (0,0), (-1,-1), "TOP"),
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#edf1f3")),
        ("LINEBELOW", (0,0), (-1,-1), .25, colors.HexColor("#d3d8db")),
        ("TOPPADDING", (0,0), (-1,-1), 3),
        ("BOTTOMPADDING", (0,0), (-1,-1), 3),
    ]))
    story.append(score_table)
    para("first three actions", heading)
    para("1. pilot regional promises targeting 90% on time; low effort, then check future coverage (q12-q13).<br/>"
         "2. review slow approvals daily; medium effort, target fewer orders waiting over 48 hours (q16).<br/>"
         f"3. get a recovery plan from {data['troubled_seller']}; medium effort, target its 2024 service limit (q11).")
    para("three risks to price into the deal", heading)
    para(f"remote delivery and low scores; a leading seller in trouble ({data['troubled_seller']}, "
         f"{data['troubled_seller_share']*100:.1f}% of gmv); and approval-linked cancellations "
         f"with {data['canceled_value']:,.0f} cad in canceled baskets. these are gross baskets, not recoverable profit.")
    para("what is still missing", heading)
    para("we need item margins, refunds and delivery costs to price profit; approval logs to find the bottleneck; "
         "and random promo/bnpl offer logs to measure causal lift. the current comparisons cannot settle those questions.")
    ci = data["growth_ci"]
    para(f"method: {k['valued_sales']:,} valued sales after duplicate and value checks; tests, effects and 95% intervals in q1-q20. "
         f"growth ci: {ci[0]*100:.2f}% to {ci[1]*100:.2f}% monthly. reviews cover {data['reviewed_delivered_coverage']*100:.1f}% "
         "of valid delivered sales; observational data, selected reviews and missing pending deliveries limit conclusions.", small)
    path = root / "docs/executive_summary.pdf"
    with NamedTemporaryFile(suffix=".pdf") as temp:
        doc = SimpleDocTemplate(temp.name, pagesize=A4, rightMargin=48, leftMargin=48,
                                topMargin=30, bottomMargin=30, title="", author="")
        doc.build(story)
        reader = PdfReader(temp.name)
        if len(reader.pages) != 1:
            raise ValueError("summary must fit one readable page")
        writer = PdfWriter()
        writer.add_page(reader.pages[0])
        writer.metadata = None
        writer.write(path)
    print("saved docs/executive_summary.pdf (one page)")


if __name__ == "__main__":
    main()
