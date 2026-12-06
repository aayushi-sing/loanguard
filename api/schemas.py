from pydantic import BaseModel, ConfigDict, Field


class CreditCardRecord(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    LIMIT_BAL: int
    PAY_0: int
    PAY_2: int
    PAY_3: int
    PAY_4: int
    PAY_5: int
    PAY_6: int
    BILL_AMT1: int
    BILL_AMT2: int
    BILL_AMT3: int
    BILL_AMT4: int
    BILL_AMT5: int
    BILL_AMT6: int
    PAY_AMT1: int
    PAY_AMT2: int
    PAY_AMT3: int
    PAY_AMT4: int
    PAY_AMT5: int
    PAY_AMT6: int


class Prediction(BaseModel):
    predicted_default: int
    default_probability: float = Field(ge=0, le=1)
