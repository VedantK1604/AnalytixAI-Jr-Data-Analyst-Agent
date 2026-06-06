"""Report generation endpoints."""

from fastapi import APIRouter, Depends
from analytixai.schemas.base import BaseResponse
from analytixai.schemas.report import ReportRequest, GeneratedReport
from analytixai.schemas.user import CurrentUser
from analytixai.api.dependencies import get_current_user
from analytixai.services.reporting.service import report_service
from analytixai.core.logging import logger

router = APIRouter(prefix="/report", tags=["Report"])


@router.post("/generate", response_model=BaseResponse)
async def generate_report(
    request: ReportRequest,
    current_user: CurrentUser = Depends(get_current_user)
):
    """Generate PDF/PPT report from analysis."""
    
    logger.info("Report generation request received", extra={
        "user_id": current_user.user_id,
        "data_id": request.data_id
    })

    try:
        report = await report_service.generate_report(
            conversation_id=request.conversation_id,
            data_id=request.data_id
        )
        
        return BaseResponse(
            message="Report generated successfully",
            data=report
        )
    except Exception as e:
        logger.error("Report generation failed", exc_info=True)
        return BaseResponse(
            success=False,
            message=f"Report generation failed: {str(e)}"
        )
