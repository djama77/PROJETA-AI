from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field


class BudgetLineInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    activity_id: int | None = None
    code: str | None = Field(default=None, max_length=50)
    category: str = Field(default="other", min_length=2, max_length=80)
    label: str = Field(min_length=2, max_length=300)
    quantity: Decimal = Field(default=Decimal("1"), gt=0, max_digits=18, decimal_places=3)
    unit: str = Field(default="unité", min_length=1, max_length=40)
    unit_cost: Decimal = Field(default=Decimal("0"), ge=0, max_digits=18, decimal_places=2)
    currency: str = Field(default="DJF", pattern=r"^[A-Z]{3}$")
    period: str | None = Field(default=None, max_length=20)
    funding_source: str | None = Field(default=None, max_length=200)
    assumption: str | None = Field(default=None, max_length=4000)
    justification: str | None = Field(default=None, max_length=4000)


class FundingSourceInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=2, max_length=200)
    source_type: str = Field(default="public", max_length=50)
    currency: str = Field(default="DJF", pattern=r"^[A-Z]{3}$")
    expected_amount: Decimal = Field(default=Decimal("0"), ge=0, max_digits=18, decimal_places=2)
    secured_amount: Decimal = Field(default=Decimal("0"), ge=0, max_digits=18, decimal_places=2)
    reference: str | None = Field(default=None, max_length=200)
    notes: str | None = Field(default=None, max_length=4000)


class ExpenditureInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    budget_line_id: int | None = None
    funding_source_id: int | None = None
    reference: str = Field(min_length=2, max_length=100)
    label: str = Field(min_length=2, max_length=300)
    expenditure_date: str = Field(pattern=r"^\d{4}-\d{2}-\d{2}$")
    amount: Decimal = Field(gt=0, max_digits=18, decimal_places=2)
    currency: str = Field(default="DJF", pattern=r"^[A-Z]{3}$")
    evidence_reference: str | None = Field(default=None, max_length=4000)


class ExpenditureReviewInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    decision: str = Field(pattern="^(verified|rejected)$")
    comment: str | None = Field(default=None, max_length=2000)
