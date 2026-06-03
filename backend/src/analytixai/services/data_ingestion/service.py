"""Data Ingestion Service."""

import uuid
import pandas as pd
from typing import Optional
from fastapi import UploadFile
from analytixai.core.logging import logger
from analytixai.schemas.user import CurrentUser
from analytixai.schemas.data import DataProfile, DataUploadResponse


class DataIngestionService:
    """Handles file uploads and initial profiling."""

    def __init__(self):
        self.data_store: dict = {}  # In-memory for now (Redis + S3 later)
        logger.info("DataIngestionService initialized")

    async def process_upload(
        self, 
        file: UploadFile, 
        current_user: CurrentUser
    ) -> DataUploadResponse:
        """Process uploaded file and generate profile."""
        
        if not file.filename:
            raise ValueError("No filename provided")

        file_ext = file.filename.split(".")[-1].lower()
        
        if file_ext not in ["csv", "xlsx", "xls"]:
            raise ValueError(f"Unsupported file type: {file_ext}")

        # Read file
        contents = await file.read()
        
        if file_ext == "csv":
            df = pd.read_csv(pd.io.common.BytesIO(contents))
        else:
            df = pd.read_excel(pd.io.common.BytesIO(contents))

        data_id = str(uuid.uuid4())

        # Create profile
        profile = DataProfile(
            filename=file.filename,
            file_type=file_ext,
            num_rows=len(df),
            num_columns=len(df.columns),
            columns=list(df.columns),
            sample_data=df.head(5).to_dict(orient="records"),
            summary_stats={
                "memory_usage_mb": round(df.memory_usage(deep=True).sum() / (1024**2), 2),
                "missing_values": int(df.isna().sum().sum())
            }
        )

        # Store temporarily (keyed by user + data_id)
        store_key = f"{current_user.user_id}:{data_id}"
        self.data_store[store_key] = {
            "dataframe": df,
            "profile": profile
        }

        logger.info("Data uploaded successfully", extra={
            "user_id": current_user.user_id,
            "data_id": data_id,
            "filename": file.filename,
            "rows": len(df)
        })

        return DataUploadResponse(
            data_id=data_id,
            filename=file.filename,
            profile=profile
        )


# Global instance
data_ingestion_service = DataIngestionService()
