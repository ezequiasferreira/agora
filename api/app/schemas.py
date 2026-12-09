from typing import Any
from decimal import Decimal
import math

from pydantic import BaseModel, Field


class QueryRequest(BaseModel):
    sql: str = Field(..., min_length=1)


class QueryResponse(BaseModel):
    success: bool
    columns: list[str]
    rows: list[list[Any]]
    row_count: int
    execution_time_ms: int
    executed_sql: str
    truncated: bool = False
    row_limit: int | None = None


class ErrorResponse(BaseModel):
    success: bool = False
    error_type: str
    message: str


class AskRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=1,
    )


class LLMUsageStep(BaseModel):
    model: str | None = None
    input_tokens: int = 0
    cached_input_tokens: int = 0
    output_tokens: int = 0
    reasoning_tokens: int = 0
    total_tokens: int = 0


class LLMCost(BaseModel):
    currency: str = "USD"
    input_cost_usd: float = 0
    cached_input_cost_usd: float = 0
    output_cost_usd: float = 0
    total_cost_usd: float = 0


class LLMUsage(BaseModel):
    model: str | None = None
    input_tokens: int = 0
    cached_input_tokens: int = 0
    output_tokens: int = 0
    reasoning_tokens: int = 0
    total_tokens: int = 0
    steps: dict[str, LLMUsageStep] | None = None
    cost: LLMCost | None = None
    cost_status: str = "UNAVAILABLE"
    usage_complete: bool = False


class VisualizationData(BaseModel):
    """Dados de apresentação derivados exclusivamente do resultado SQL."""
    columns: list[str]
    rows: list[list[Any]]
    numeric_columns: list[int]


def preparar_visualizacao(columns, rows) -> VisualizationData | None:
    if not columns or rows is None or any(len(row) != len(columns) for row in rows):
        return None

    def is_numeric(value):
        return isinstance(value, (int, float, Decimal)) and not isinstance(value, bool)

    def encode(value):
        # Decimal e inteiros grandes não devem perder precisão no JSON/JS.
        if isinstance(value, Decimal):
            return format(value, "f") if value.is_finite() else None
        if isinstance(value, float):
            return value if math.isfinite(value) else None
        if isinstance(value, int) and not isinstance(value, bool) and abs(value) > 2**53 - 1:
            return str(value)
        return value

    numeric_columns = []
    for index in range(len(columns)):
        values = [row[index] for row in rows if row[index] is not None]
        if values and all(is_numeric(value) for value in values):
            numeric_columns.append(index)

    return VisualizationData(
        columns=list(columns),
        rows=[[encode(value) for value in row] for row in rows],
        numeric_columns=numeric_columns,
    )


class AskResponse(BaseModel):
    success: bool
    status: str
    answer: str | None = None
    generated_sql: str | None = None
    columns: list[str] | None = None
    rows: list[list[Any]] | None = None
    row_count: int | None = None
    execution_time_ms: int | None = None
    usage: LLMUsage | None = None
    visualization: VisualizationData | None = None
    query_limitation: str | None = None
    answer_limitation: str | None = None
    truncated: bool = False
    row_limit: int | None = None
