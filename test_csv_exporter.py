import csv
import os
import tempfile

from csv_exporter import CSVExporter


payroll_results = [
    {
        "employee_id": "LFR001",
        "employee_name": "Kenny Olatunji",
        "department": "Engineering",
        "total_hours": 80.0,
        "regular_hours": 75.0,
        "overtime_hours": 5.0,
        "incomplete_records": 1,
        "payroll_status": "REVIEW_REQUIRED"
    }
]

expected_headers = [
    "employee_id",
    "employee_name",
    "department",
    "total_hours",
    "regular_hours",
    "overtime_hours",
    "incomplete_records",
    "payroll_status"
]

exporter = CSVExporter()

with tempfile.NamedTemporaryFile(
    mode="w",
    suffix=".csv",
    delete=False
) as temp_file:
    filename = temp_file.name

try:
    success = exporter.export(payroll_results, filename)

    assert success is True

    with open(filename, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        assert reader.fieldnames == expected_headers

        rows = list(reader)

    assert len(rows) == 1
    assert rows[0]["employee_id"] == "LFR001"
    assert rows[0]["total_hours"] == "80.0"
    assert rows[0]["overtime_hours"] == "5.0"
    assert rows[0]["payroll_status"] == "REVIEW_REQUIRED"

    assert "week_start" not in rows[0]
    assert "week_end" not in rows[0]

    assert exporter.export([], filename) is False

    print("CSV exporter test passed.")
    print("Correct headers:", len(expected_headers))
    print("Monthly employee rows:", len(rows))
    print("Empty payroll handling: passed")

finally:
    if os.path.exists(filename):
        os.remove(filename)