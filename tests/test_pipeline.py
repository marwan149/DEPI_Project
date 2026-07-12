from pathlib import Path

from pipeline.etl import run_student_pipeline


def test_run_student_pipeline_creates_outputs(tmp_path):
    raw_csv = Path("data/raw/student_bigdata.csv")
    processed_csv = tmp_path / "student_bigdata_processed.csv"
    db_path = tmp_path / "student_performance.db"

    result = run_student_pipeline(
        raw_csv_path=raw_csv,
        processed_csv_path=processed_csv,
        db_path=db_path,
        build_warehouse=False,
        backup_existing_db=False,
    )

    assert result["status"] == "success"
    assert processed_csv.exists()
    assert db_path.exists()
    assert result["rows_loaded"] > 0
    assert result["stats"]["students"] > 0
    assert result["stats"]["scores"] > 0
    assert "analytics" in result
    assert "clustering" in result["analytics"]
    assert "prediction" in result["analytics"]
    assert "application" in result
    assert result["application"]["routes"] > 0
    assert result["application"]["frontend"]["index_exists"] is True
    assert result["application"]["frontend"]["dashboard_js_exists"] is True
    assert result["application"]["frontend"]["index_served"] is True
    assert result["application"]["frontend"]["dashboard_js_served"] is True
    assert result["application"]["api"]["health_status"] == 200
    assert result["application"]["api"]["root_status"] in {200, 307}
    assert result["application"]["api"]["login_status"] == 200
    assert result["application"]["api"]["dashboard_status"] == 200
    assert result["application"]["api"]["students_status"] == 200
    assert result["application"]["api"]["analytics_status"] == 200
    assert result["application"]["api"]["warehouse_status"] == 200
