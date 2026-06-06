"""Enhanced Report and PPT Generation Service."""

import uuid
from pathlib import Path
from datetime import datetime
from pptx import Presentation
from pptx.util import Inches
from weasyprint import HTML
from analytixai.core.logging import logger
from analytixai.schemas.report import GeneratedReport


class ReportService:
    """Enhanced Report and PPT Generation."""

    def __init__(self):
        self.output_dir = Path("data/reports")
        self.output_dir.mkdir(parents=True, exist_ok=True)
        logger.info("ReportService initialized")

    async def generate_report(
        self,
        conversation_id: str,
        data_id: str = None,
        analysis_text: str = "Analysis Summary",
        visualizations: list = None,
        cleaning_report: dict = None
    ) -> GeneratedReport:
        """Generate enhanced PDF and PPT report."""
        
        report_id = str(uuid.uuid4())[:12]
        base_path = self.output_dir / report_id

        # === Enhanced PPT Generation ===
        ppt_path = base_path.with_suffix(".pptx")
        prs = Presentation()

        # Slide 1: Title
        slide = prs.slides.add_slide(prs.slide_layouts[0])
        slide.shapes.title.text = "AnalytixAI Analysis Report"
        slide.placeholders[1].text = f"Generated on {datetime.now().strftime('%Y-%m-%d %H:%M')}"

        # Slide 2: Executive Summary
        slide = prs.slides.add_slide(prs.slide_layouts[1])
        slide.shapes.title.text = "Executive Summary"
        content = slide.placeholders[1]
        content.text = analysis_text[:800]

        # Slide 3: Cleaning Report (if available)
        if cleaning_report:
            slide = prs.slides.add_slide(prs.slide_layouts[1])
            slide.shapes.title.text = "Data Cleaning Summary"
            content = slide.placeholders[1]
            content.text = str(cleaning_report)

        # Add Visualization Slides
        if visualizations:
            for i, viz in enumerate(visualizations[:3]):  # Max 3 charts
                slide = prs.slides.add_slide(prs.slide_layouts[5])  # Blank slide
                title = slide.shapes.title
                title.text = viz.get("title", f"Chart {i+1}")

        prs.save(ppt_path)

        # === Simple PDF Generation ===
        pdf_path = base_path.with_suffix(".pdf")
        html_content = f"""
        <h1>AnalytixAI Report</h1>
        <p>{analysis_text}</p>
        <h2>Cleaning Report</h2>
        <p>{cleaning_report}</p>
        """
        HTML(string=html_content).write_pdf(pdf_path)

        logger.info("Enhanced report generated", extra={
            "report_id": report_id,
            "conversation_id": conversation_id,
            "charts_included": len(visualizations) if visualizations else 0
        })

        return GeneratedReport(
            report_id=report_id,
            pdf_url=f"/reports/{report_id}.pdf",
            ppt_url=f"/reports/{report_id}.pptx",
            message="Enhanced report generated successfully"
        )


# Global instance
report_service = ReportService()
