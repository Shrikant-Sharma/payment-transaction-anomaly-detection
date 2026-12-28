import importlib.util
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("job", ROOT / "databricks" / "prescribing_job.py")
job = importlib.util.module_from_spec(spec)
spec.loader.exec_module(job)


def test_linear_floor():
    import numpy as np
    session = pytest.importorskip("pyspark.sql").SparkSession
    spark = session.builder.master("local[2]").getOrCreate()
    try:
        frame = spark.sql("""
            SELECT CAST(id AS STRING) npi, 2024 data_year, 100 + id * 10 class_claims,
                   1 brand_claims, 0.01 brand_share, 'A' specialty, 'ME' state FROM range(4)
        """)
        saved = {}
        tables = SimpleNamespace(read=lambda k: frame if k == "silver_prescribers" else frame.select("npi"),
                                 write=lambda data, key: saved.update({key: data}))
        rule = {"class_volume_at_least_percentile": 75, "brand_share_at_most": 0.2}
        job.gold(spark, tables, None, {"target_rule": rule})
        counts = [100, 110, 120, 130]
        selected = sorted(r.class_claims for r in saved["gold_target_list"].collect())
        assert selected == [n for n in counts if n >= np.percentile(counts, 75)]
    finally:
        spark.stop()
