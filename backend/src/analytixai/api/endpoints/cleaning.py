"""Data Cleaning endpoints."""

from fastapi import APIRouter, Depends
from analytixai.schemas.base import BaseResponse
from analytixai.schemas.data_cleaning import DataCleaningRequest, CleaningReport
from analytixai.schemas.user import CurrentUser
from analytixai.api.dependencies import get_current_user
from analytixai.services.data_cleaning.service import data_cleaning_service
from analytixai.core.logging import logger

router = APIRouter(prefix="/data", tags=["Data"])


@router.post("/clean", response_model=BaseResponse)
async def clean_data(
    request: DataCleaningRequest,
    current_user: CurrentUser = Depends(get_current_user)
):
    """Clean a dataset."""
    
    logger.info("Data cleaning request received", extra={
        "user_id": current_user.user_id,
        "data_id": request.data_id,
        "auto_clean": request.auto_clean
    })

    try:
        _, report = await data_cleaning_service.clean_data(
            data_id=request.data_id,
            current_user=current_user,
            custom_instructions=request.custom_instructions,
            auto_clean=request.auto_clean
        )
        
        return BaseResponse(
            message="Data cleaned successfully",
            data=report
        )
    except Exception as e:
        logger.error("Data cleaning failed", exc_info=True)
        return BaseResponse(
            success=False,
            message=f"Cleaning failed: {str(e)}"
        )
