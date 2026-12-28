
import json
import csv
import os

from payroll import PayrollProcessor
from csv_exporter import CSVExporter


# Load December 2026 mock attendance.
with open("mock_attendance.json", "r", encoding="utf-8") as file:
    attendance_records = json.load(file)


# Process monthly payroll.
processor = PayrollProcessor()
payroll_results = processor.process(attendance_records, 2026, 12)

assert payroll_results, "Expected monthly payroll results."

# Export payroll report.
exporter = CSVExporter()
filename = "integration_test_report.csv"

success = exporter.export(payroll_results, filename)

assert success is True, "CSV export failed."

# Verify exported report.
with open(filename, "r", newline="", encoding="utf-8") as file:
    reader = csv.DictReader(file)
    rows = list(reader)

assert len(rows) == len(payroll_results)
assert all("week_start" not in row for row in rows)
assert all("week_end" not in row for row in rows)

print("Integration test passed.")
print("Attendance records:", len(attendance_records))
print("Monthly payroll results:", len(payroll_results))
print("CSV rows:", len(rows))
print("CSV file:", filename)

for row in rows:
    print("-" * 40)
    print("Employee:", row["employee_name"])
    print("Department:", row["department"])
    print("Total hours:", row["total_hours"])
    print("Regular hours:", row["regular_hours"])
    print("Overtime hours:", row["overtime_hours"])
    print("Incomplete records:", row["incomplete_records"])
    print("Payroll status:", row["payroll_status"])
