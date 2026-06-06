"""Data Cleaning & Processing Service."""

import pandas as pd
from typing import Tuple
from analytixai.core.logging import logger
from analytixai.schemas.user import CurrentUser
from analytixai.schemas.data_cleaning import CleaningReport
from analytixai.services.data_ingestion.service import data_ingestion_service


class DataCleaningService:
    """Handles data cleaning and preprocessing."""

    async def clean_data(
        self,
        data_id: str,
        current_user: CurrentUser,
        custom_instructions: str = None
    ) -> Tuple[pd.DataFrame, CleaningReport]:
        """Auto clean dataset with optional LLM guidance."""
        
        store_key = f"{current_user.user_id}:{data_id}"
        data_entry = data_ingestion_service.data_store.get(store_key)
        
        if not data_entry:
            raise ValueError("Data not found")

        df = data_entry["dataframe"].copy()
        original_shape = df.shape

        operations = []

        # Basic cleaning
        # 1. Remove duplicates
        duplicates = df.duplicated().sum()
        if duplicates > 0:
            df = df.drop_duplicates()
            operations.append(f"Removed {duplicates} duplicate rows")

        # 2. Handle missing values
        missing = df.isna().sum().sum()
        if missing > 0:
            df = df.fillna(df.median(numeric_only=True))
            operations.append(f"Filled {missing} missing values with median")

        # 3. Basic type conversion (future: LLM guided)
        for col in df.select_dtypes(include=['object']).columns:
            try:
                df[col] = pd.to_numeric(df[col], errors='ignore')
            except:
                pass

        cleaned_shape = df.shape

        report = CleaningReport(
            original_rows=original_shape[0],
            original_columns=original_shape[1],
            cleaned_rows=cleaned_shape[0],
            missing_values_filled=missing,
            duplicates_removed=duplicates,
            operations=operations,
            summary=f"Cleaned from {original_shape} to {cleaned_shape}"
        )

        # Update store with cleaned data
        data_entry["dataframe"] = df
        data_entry["profile"] = data_entry.get("profile")  # Update profile later

        logger.info("Data cleaning completed", extra={
            "user_id": current_user.user_id,
            "data_id": data_id,
            "operations": len(operations)
        })

        return df, report


# Global instance
data_cleaning_service = DataCleaningService()
