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
results = processor.process(records)

exporter = CSVExporter()
exporter.export(results, "payroll_metadata_test.csv")

print("Metadata test completed.")