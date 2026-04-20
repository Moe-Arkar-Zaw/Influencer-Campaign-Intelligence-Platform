# data/generate_pdfs.py
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import random, os

os.makedirs("data/raw/pdf_reports", exist_ok=True)

templates = [
    ("Q1 2024 Instagram Fashion Report",
     "Campaign exceeded engagement targets by 23%. Micro-influencers in the 50K-200K follower range "
     "generated the highest ROI at 4.2x spend. Recommend increasing budget allocation to TikTok "
     "crossover creators. Sentiment analysis revealed strong audience affinity for sustainability messaging."),
    ("YouTube Tech Campaign Summary Q2 2024",
     "Technology vertical performance remained strong with average view duration of 8.4 minutes. "
     "Conversion rate of 3.1% outperformed industry benchmark of 1.8%. Mid-tier creators (500K-1M) "
     "delivered best cost-per-acquisition at $12.40. Video length 8-12 minutes correlated with highest CTR."),
    ("TikTok Fitness Campaign Analysis",
     "Short-form video content drove unprecedented reach with 2.3M organic impressions beyond paid distribution. "
     "Challenge-format posts achieved 340% higher engagement than standard promotional content. "
     "Recommend partnering with nano-influencers for authenticity uplift in Q3."),
]

for i, (title, body) in enumerate(templates):
    path = f"data/raw/pdf_reports/report_{i+1:02d}.pdf"
    c = canvas.Canvas(path, pagesize=letter)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, 750, title)
    c.setFont("Helvetica", 11)
    # Word-wrap the body text
    words, line, lines = body.split(), "", []
    for w in words:
        if len(line) + len(w) + 1 > 85:
            lines.append(line)
            line = w
        else:
            line = (line + " " + w).strip()
    lines.append(line)
    y = 700
    for ln in lines:
        c.drawString(50, y, ln)
        y -= 18
    c.save()
    print(f"Created {path}")