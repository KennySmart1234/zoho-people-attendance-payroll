import json
import sys

from payroll import PayrollProcessor
from csv_exporter import CSVExporter


if len(sys.argv) != 3:
    print("Usage: python test_mock_payroll.py YEAR MONTH")
    sys.exit(1)


try:
    year = int(sys.argv[1])
    month = int(sys.argv[2])
except ValueError:
    print("Year and month must be numbers.")
    sys.exit(1)


if month < 1 or month > 12:
    print("Month must be between 1 and 12.")
    sys.exit(1)


with open("mock_attendance.json", "r", encoding="utf-8") as file:
    attendance_records = json.load(file)


monthly_records = [
    record
    for record in attendance_records
    if record["attendance_date"].startswith(f"{year:04d}-{month:02d}")
]


if not monthly_records:
    month_name = __import__("datetime").date(year, month, 1).strftime("%B %Y")
    print(f"There were no attendance records for {month_name}.")
    sys.exit(0)


processor = PayrollProcessor()

results = processor.process(
    attendance_records,
    year,
    month
)


exporter = CSVExporter()

exporter.export(
    results,
    "mock_payroll_report.csv"
)

print("Mock payroll CSV generated successfully.")
print("Employees processed:", len(results))