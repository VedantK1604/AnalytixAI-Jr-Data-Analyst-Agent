"""Intelligent Visualization Engine."""

import json
import plotly.express as px
import plotly.graph_objects as go
from typing import List, Dict, Any, Optional
from analytixai.core.logging import logger
from analytixai.schemas.user import CurrentUser
from analytixai.services.data_ingestion.service import data_ingestion_service


class VisualizationService:
    """Auto-generates relevant visualizations based on data and intent."""

    async def generate_visualizations(
        self,
        data_id: str,
        user_query: str,
        current_user: CurrentUser
    ) -> List[Dict[str, Any]]:
        """Generate 2-4 relevant Plotly charts."""
        
        store_key = f"{current_user.user_id}:{data_id}"
        data_entry = data_ingestion_service.data_store.get(store_key)
        
        if not data_entry:
            return []

        df = data_entry["dataframe"]
        charts = []

        try:
            # Simple intelligent selection based on data characteristics
            numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
            categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()
            
            # Chart 1: Bar chart (if categorical + numeric)
            if categorical_cols and numeric_cols:
                col1 = categorical_cols[0]
                col2 = numeric_cols[0]
                fig = px.bar(df, x=col1, y=col2, title=f"{col2} by {col1}")
                charts.append({
                    "type": "bar",
                    "title": f"{col2} by {col1}",
                    "figure_json": json.loads(fig.to_json())
                })

            # Chart 2: Scatter (if multiple numeric columns)
            if len(numeric_cols) >= 2:
                fig = px.scatter(df, x=numeric_cols[0], y=numeric_cols[1], 
                               title=f"{numeric_cols[0]} vs {numeric_cols[1]}")
                charts.append({
                    "type": "scatter",
                    "title": f"{numeric_cols[0]} vs {numeric_cols[1]}",
                    "figure_json": json.loads(fig.to_json())
                })

            # Chart 3: Pie (if categorical)
            if categorical_cols:
                fig = px.pie(df, names=categorical_cols[0], title=f"Distribution by {categorical_cols[0]}")
                charts.append({
                    "type": "pie",
                    "title": f"Distribution by {categorical_cols[0]}",
                    "figure_json": json.loads(fig.to_json())
                })

            logger.info("Visualizations generated", extra={
                "user_id": current_user.user_id,
                "data_id": data_id,
                "chart_count": len(charts)
            })

            return charts[:4]  # Max 4 charts

        except Exception as e:
            logger.error("Visualization generation failed", exc_info=True)
            return []


# Global instance
visualization_service = VisualizationService()
