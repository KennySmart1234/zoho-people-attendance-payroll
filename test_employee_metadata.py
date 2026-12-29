
import json

from payroll import PayrollProcessor
from csv_exporter import CSVExporter


with open("mock_attendance.json", "r") as file:
    records = json.load(file)

for record in records:
    record["email"] = f"{record['employee_id'].lower()}@example.com"
    record["department"] = "Field Maintenance"
    record["designation"] = "Field Technician"

processor = PayrollProcessor()
results = processor.process(records, 2026, 12)

# Verify that monthly payroll retains department metadata.
for result in results:
    assert "department" in result
    assert result["department"] == "Field Maintenance"

exporter = CSVExporter()
success = exporter.export(results, "payroll_metadata_test.csv")

assert success is True

print("Employee metadata and monthly payroll test passed.")
print("Employees processed:", len(results))
