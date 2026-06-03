"""Data ingestion endpoints."""

from fastapi import APIRouter, Depends, UploadFile, File
from analytixai.schemas.base import BaseResponse
from analytixai.schemas.data import DataUploadResponse
from analytixai.schemas.user import CurrentUser
from analytixai.api.dependencies import get_current_user
from analytixai.services.data_ingestion.service import data_ingestion_service
from analytixai.core.logging import logger

router = APIRouter(prefix="/data", tags=["Data"])


@router.post("/upload", response_model=BaseResponse)
async def upload_data(
    file: UploadFile = File(...),
    current_user: CurrentUser = Depends(get_current_user)
):
    """Upload CSV or Excel file for analysis."""
    
    logger.info("Data upload request received", extra={
        "user_id": current_user.user_id,
        "filename": file.filename
    })

    try:
        result = await data_ingestion_service.process_upload(file, current_user)
        
        return BaseResponse(
            message="Data uploaded successfully",
            data=result
        )
    except Exception as e:
        logger.error("Data upload failed", exc_info=True, extra={"user_id": current_user.user_id})
        return BaseResponse(
            success=False,
            message=f"Upload failed: {str(e)}"
        )
