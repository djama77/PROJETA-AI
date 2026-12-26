from datetime import date
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field, model_validator


class IndicatorInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    result_id: int | None = None
    logframe_entry_id: int | None = None
    code: str = Field(min_length=2, max_length=80)
    name: str = Field(min_length=3, max_length=300)
    definition: str = Field(min_length=5, max_length=5000)
    unit: str = Field(min_length=1, max_length=80)
    baseline: Decimal | None = None
    target: Decimal
    direction: str = Field(default="increase", pattern="^(increase|decrease)$")
    frequency: str = Field(default="quarterly", pattern="^(monthly|quarterly|semiannual|annual|one_off)$")
    verification_source: str = Field(min_length=3, max_length=5000)
    disaggregation: str | None = Field(default=None, max_length=3000)


class ObservationInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    period_start: date
    period_end: date
    value: Decimal
    disaggregation_values: dict[str, Decimal] | None = None
    source_reference: str = Field(min_length=2, max_length=5000)
    comment: str | None = Field(default=None, max_length=4000)

    @model_validator(mode="after")
    def valid_period(self):
        if self.period_end < self.period_start:
            raise ValueError("La fin de période doit être postérieure au début.")
        if self.disaggregation_values is not None:
            if not self.disaggregation_values:
                raise ValueError("Les valeurs désagrégées ne peuvent pas être vides.")
            if any(not key.strip() or value < 0 for key, value in self.disaggregation_values.items()):
                raise ValueError("Les catégories doivent être renseignées et les valeurs positives ou nulles.")
        return self


class ObservationReviewInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    decision: str = Field(pattern="^(verified|rejected)$")
    comment: str | None = Field(default=None, max_length=4000)
