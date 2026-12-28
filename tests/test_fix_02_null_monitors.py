import importlib.util
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("job", ROOT / "databricks" / "prescribing_job.py")
job = importlib.util.module_from_spec(spec)
spec.loader.exec_module(job)


def test_null_rows_stop_the_job():
    session = pytest.importorskip("pyspark.sql").SparkSession
    spark = session.builder.master("local[2]").getOrCreate()
    try:
        frame = spark.sql("""
            SELECT * FROM VALUES ('1234567890', 22, 'A', 'a'), (NULL, NULL, 'B', 'b')
            AS sample(Prscrbr_NPI, Tot_Clms, Brnd_Name, Gnrc_Name)
        """)
        args = SimpleNamespace(settings=str(ROOT / "settings.json"))
        with pytest.raises(RuntimeError, match="npi_not_ten_digits.*rows_under_the_publication_floor"):
            job.monitors(spark, SimpleNamespace(read=lambda key: frame), args, {})
    finally:
        spark.stop()
