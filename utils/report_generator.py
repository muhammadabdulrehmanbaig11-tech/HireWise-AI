"""
PDF Report Generator using ReportLab (supports Unicode, with fixed column widths)
Now includes Bias Warnings, Interview Questions, and Skill Gap Plans.
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.units import inch
from datetime import datetime
import pandas as pd
import streamlit as st

def generate_report(results_df_display: pd.DataFrame, jd_preview: str, matcher_name: str, output_path: str = "screening_report.pdf") -> str:
    """
    Generate a PDF report with detailed sections per candidate.
    """
    doc = SimpleDocTemplate(output_path, pagesize=A4, 
                            leftMargin=0.5*inch, rightMargin=0.5*inch,
                            topMargin=0.5*inch, bottomMargin=0.5*inch,
                            title="Resume Screening Report")
    styles = getSampleStyleSheet()
    
    # Custom styles
    styles.add(ParagraphStyle(name='Normal_Unicode', parent=styles['Normal'], fontName='Helvetica', fontSize=9))
    styles.add(ParagraphStyle(name='Title_Unicode', parent=styles['Title'], fontName='Helvetica-Bold', fontSize=14))
    styles.add(ParagraphStyle(name='Heading_Unicode', parent=styles['Heading2'], fontName='Helvetica-Bold', fontSize=11))
    styles.add(ParagraphStyle(name='TableHeader', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=9, alignment=1))
    styles.add(ParagraphStyle(name='TableCell', parent=styles['Normal'], fontName='Helvetica', fontSize=8, alignment=0))
    
    story = []
    
    story.append(Paragraph("HireWise AI - Resume Screening Report", styles['Title_Unicode']))
    story.append(Spacer(1, 12))
    
    story.append(Paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles['Normal_Unicode']))
    story.append(Paragraph(f"Matcher: {matcher_name}", styles['Normal_Unicode']))
    story.append(Spacer(1, 12))
    
    story.append(Paragraph("Job Description (excerpt):", styles['Heading_Unicode']))
    jd_para = Paragraph(jd_preview.replace('\n', '<br/>'), styles['Normal_Unicode'])
    story.append(jd_para)
    story.append(Spacer(1, 12))
    
    top_results = results_df_display.head(20)
    actual_count = len(top_results)
    story.append(Paragraph(f"Ranked Candidates Summary ({actual_count}):", styles['Heading_Unicode']))
    story.append(Spacer(1, 6))
    
    col_widths = [0.5*inch, 1.5*inch, 0.7*inch, 0.5*inch, 1.2*inch, 2.4*inch]
    headers = ["Rank", "Name", "ATS %", "Exp", "Category", "Bias Warnings"]
    table_data = [[Paragraph(h, styles['TableHeader']) for h in headers]]
    
    for _, row in top_results.iterrows():
        rank = str(row.get('Rank', ''))
        name = str(row.get('Name', 'Unknown'))[:30]
        ats = f"{row.get('ATS_Total', 0):.1f}%"
        exp = str(row.get('Exp(yrs)', 'N/A'))
        category = str(row.get('Category', 'N/A'))
        bias = str(row.get('Bias Warnings', 'N/A'))
        
        row_data = [
            Paragraph(rank, styles['TableCell']),
            Paragraph(name, styles['TableCell']),
            Paragraph(ats, styles['TableCell']),
            Paragraph(exp, styles['TableCell']),
            Paragraph(category, styles['TableCell']),
            Paragraph(bias, styles['TableCell'])
        ]
        table_data.append(row_data)
    
    table = Table(table_data, colWidths=col_widths, repeatRows=1)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.grey),
        ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
        ('ALIGN', (0,0), (-1,0), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,0), 9),
        ('BOTTOMPADDING', (0,0), (-1,0), 4),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey)
    ]))
    story.append(table)
    story.append(Spacer(1, 20))
    
    # Detailed sections for each candidate
    story.append(Paragraph("Candidate Details & Interview Questions", styles['Title_Unicode']))
    story.append(Spacer(1, 12))
    
    for _, row in top_results.iterrows():
        fname = row.get('Filename', '')
        name = row.get('Name', fname)
        story.append(Paragraph(f"{name} (Rank: {row.get('Rank')})", styles['Heading_Unicode']))
        
        # Details
        details = f"Email: {row.get('Email', 'N/A')} | Phone: {row.get('Phone', 'N/A')} | Score: {row.get('ATS_Total', 0):.1f}%"
        story.append(Paragraph(details, styles['Normal_Unicode']))
        
        # Bias
        if row.get('Bias Warnings', '') == '⚠️ Yes':
            bw = st.session_state.bias_warnings_map.get(fname, [])
            story.append(Paragraph(f"<b>Bias Warnings:</b> {'; '.join(bw)}", styles['Normal_Unicode']))
            
        # Questions
        questions = st.session_state.questions_map.get(fname, {})
        if questions:
            story.append(Spacer(1, 4))
            story.append(Paragraph("<b>Suggested Interview Questions:</b>", styles['Normal_Unicode']))
            for cat, qs in questions.items():
                if qs:
                    story.append(Paragraph(f"<i>{cat}:</i>", styles['Normal_Unicode']))
                    for q in qs:
                        story.append(Paragraph(f"• {q}", styles['Normal_Unicode']))
        
        story.append(Spacer(1, 12))
    
    doc.build(story)
    return output_path