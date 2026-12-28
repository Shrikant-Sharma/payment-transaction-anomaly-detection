import json
from pathlib import Path


def test_value_floor_is_for_sample():
    path = Path(__file__).resolve().parents[1] / "notebooks" / "01_data_features.ipynb"
    source = "".join(json.loads(path.read_text())["cells"][11]["source"])
    assert "$500/year" not in source
    assert "sampled value" in source
