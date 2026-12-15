from datetime import date

from pydantic import BaseModel, Field, model_validator


class FactRow(BaseModel):
    cik: int = Field(gt=0)
    taxonomy: str
    concept: str
    unit: str
    period_start: date | None = None
    period_end: date
    value: float
    accession_number: str = Field(pattern=r"^\d{10}-\d{2}-\d{6}$")
    form: str
    filed_date: date

    @model_validator(mode="after")
    def start_before_end(self):
        if self.period_start and self.period_start > self.period_end:
            raise ValueError("period_start is after period_end")
        return self
