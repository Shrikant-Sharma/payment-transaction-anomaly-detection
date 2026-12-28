import json
from pathlib import Path

import pytest


def test_equal_totals_and_state_counts():
    session = pytest.importorskip("pyspark.sql").SparkSession
    from pyspark.sql import functions as F

    path = Path(__file__).resolve().parents[1] / "notebooks" / "03_pyspark_pipeline.ipynb"
    cells = json.loads(path.read_text())["cells"]
    spark = session.builder.master("local[2]").getOrCreate()
    try:
        df = spark.sql("""
            SELECT * FROM VALUES
              (1, 'A', 'B', 'C', 10, 'WI', 'Z'), (1, 'A', 'B', 'C', 10, 'ME', 'A'),
              (2, 'A', 'B', 'C', 10, 'ME', 'A'), (2, 'A', 'B', 'C', 10, 'WI', 'Z')
            AS p(Covered_Recipient_NPI, Covered_Recipient_First_Name, Covered_Recipient_Last_Name,
                 Covered_Recipient_Specialty_1, Total_Amount_of_Payment_USDollars, Recipient_State,
                 Applicable_Manufacturer_or_Applicable_GPO_Making_Payment_Name)
        """)
        ctx = {"spark": spark, "df": df, "F": F}
        exec("".join(cells[6]["source"]), ctx)
        exec("".join(cells[9]["source"]).split("t0 = time.time()")[0], ctx)
        for name in ("hcp_features_dfapi", "hcp_features_sql"):
            got = ctx[name].select("primary_state", "top_company_name").collect()
            assert [tuple(row) for row in got] == [("ME", "A")] * 2
    finally:
        spark.stop()
