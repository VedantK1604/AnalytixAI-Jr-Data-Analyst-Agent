"""Data Cleaning & Processing Service - User Controlled."""

import pandas as pd
from typing import Tuple, Optional
from analytixai.core.logging import logger
from analytixai.schemas.user import CurrentUser
from analytixai.schemas.data_cleaning import CleaningReport
from analytixai.services.data_ingestion.service import data_ingestion_service


class DataCleaningService:
    """Handles data cleaning with user control."""

    async def clean_data(
        self,
        data_id: str,
        current_user: CurrentUser,
        auto_clean: bool = False,
        custom_instructions: Optional[str] = None
    ) -> Tuple[pd.DataFrame, CleaningReport]:
        
        store_key = f"{current_user.user_id}:{data_id}"
        data_entry = data_ingestion_service.data_store.get(store_key)
        
        if not data_entry:
            raise ValueError("Data not found")

        df = data_entry["dataframe"].copy()
        original_shape = df.shape
        operations = []

        if auto_clean:
            # === Auto Cleaning Logic ===
            duplicates = df.duplicated().sum()
            if duplicates > 0:
                df = df.drop_duplicates()
                operations.append(f"Removed {duplicates} duplicate rows")

            missing = df.isna().sum().sum()
            if missing > 0:
                df = df.fillna(df.median(numeric_only=True))
                operations.append(f"Filled {missing} missing values with median")

            operations.append("✅ Auto-cleaning applied successfully")
        else:
            operations.append("Manual / Custom cleaning mode activated (no auto changes)")

        cleaned_shape = df.shape

        report = CleaningReport(
            original_rows=original_shape[0],
            original_columns=original_shape[1],
            cleaned_rows=cleaned_shape[0],
            missing_values_filled=0,
            duplicates_removed=0,
            operations=operations,
            summary=f"Cleaned from {original_shape} to {cleaned_shape}"
        )

        # Update the stored dataframe
        data_entry["dataframe"] = df

        logger.info("Data cleaning completed", extra={
            "user_id": current_user.user_id,
            "data_id": data_id,
            "auto_clean": auto_clean,
            "operations_count": len(operations)
        })

        return df, report


# Global instance
data_cleaning_service = DataCleaningService()
