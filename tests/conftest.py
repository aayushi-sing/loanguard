import pandas as pd
import pytest

from src.data.ingestion import TARGET
from src.data.preprocessing import FEATURES


@pytest.fixture
def sample_data() -> pd.DataFrame:
    data = {feature: list(range(20)) for feature in FEATURES}
    return pd.DataFrame(data).assign(ID=range(20), **{TARGET: [0] * 10 + [1] * 10})
