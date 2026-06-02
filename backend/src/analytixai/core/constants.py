"""Application-wide constants."""

from enum import Enum

class OutputType(str, Enum):
    """Possible output types for analytics requests."""
    TABLE_ONLY = "table_only"
    TABLE_GRAPHS = "table_graphs"
    REPORT = "report"
    PPT = "ppt"


class AgentType(str, Enum):
    """Types of agents in the system."""
    SUPERVISOR = "supervisor"
    DATA_RETRIEVAL = "data_retrieval"
    VISUALIZATION = "visualization"
    REPORT_GENERATOR = "report_generator"


# Common status codes
class Status(str, Enum):
    SUCCESS = "success"
    ERROR = "error"
    IN_PROGRESS = "in_progress"
