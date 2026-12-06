from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

RepaymentStatus = Annotated[int, Field(ge=-2, le=8)]
PaymentAmount = Annotated[int, Field(ge=0)]


class CreditCardRecord(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    LIMIT_BAL: int = Field(gt=0)
    PAY_0: RepaymentStatus
    PAY_2: RepaymentStatus
    PAY_3: RepaymentStatus
    PAY_4: RepaymentStatus
    PAY_5: RepaymentStatus
    PAY_6: RepaymentStatus
    BILL_AMT1: int
    BILL_AMT2: int
    BILL_AMT3: int
    BILL_AMT4: int
    BILL_AMT5: int
    BILL_AMT6: int
    PAY_AMT1: PaymentAmount
    PAY_AMT2: PaymentAmount
    PAY_AMT3: PaymentAmount
    PAY_AMT4: PaymentAmount
    PAY_AMT5: PaymentAmount
    PAY_AMT6: PaymentAmount
    SEX: int = Field(ge=1, le=2)
    EDUCATION: int = Field(ge=0, le=6)
    MARRIAGE: int = Field(ge=0, le=3)
    AGE: int = Field(ge=18, le=100)


class Prediction(BaseModel):
    risk_probability: float = Field(ge=0, le=1)
    decision: Literal["flag", "no_flag"]
    threshold: float = Field(ge=0, le=1)
    disclaimer: str
