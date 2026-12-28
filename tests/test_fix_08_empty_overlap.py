from test_pipeline import MATCH


def test_no_true_overlap():
    result = MATCH.score({0: (0.1, None)}, {0: "a"}, {0: False}, 0.95)
    assert result["recall"] is None and result["findable"] == 0
    assert MATCH.percentage(result["recall"]) == "undefined"
