"""Report and PPT Generation Service."""

import uuid
from datetime import datetime
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches
from analytixai.core.logging import logger
from analytixai.schemas.report import GeneratedReport


class ReportService:
    """Generates PDF and PPT reports."""

    def __init__(self):
        self.output_dir = Path("data/reports")
        self.output_dir.mkdir(parents=True, exist_ok=True)
        logger.info("ReportService initialized")

    async def generate_report(
        self,
        conversation_id: str,
        data_id: str = None,
        analysis_text: str = "",
        visualizations: list = None
    ) -> GeneratedReport:
        """Generate PDF and PPT report."""
        
        report_id = str(uuid.uuid4())[:8]
        base_path = self.output_dir / report_id

        # Simple PPT Generation
        ppt_path = base_path.with_suffix(".pptx")
        prs = Presentation()
        
        # Title Slide
        slide = prs.slides.add_slide(prs.slide_layouts[0])
        title = slide.shapes.title
        title.text = "AnalytixAI Analysis Report"

        # Content Slide
        slide = prs.slides.add_slide(prs.slide_layouts[1])
        title = slide.shapes.title
        title.text = "Analysis Summary"
        content = slide.placeholders[1]
        content.text = analysis_text[:1000]  # Truncated for slide

        prs.save(ppt_path)

        logger.info("Report generated", extra={
            "report_id": report_id,
            "conversation_id": conversation_id,
            "has_ppt": True
        })

        return GeneratedReport(
            report_id=report_id,
            ppt_url=f"/reports/{report_id}.pptx",
            message="Report generated successfully"
        )


# Global instance
report_service = ReportService()
