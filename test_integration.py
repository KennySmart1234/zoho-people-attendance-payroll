import json

from payroll import PayrollProcessor
from csv_exporter import CSVExporter


with open("mock_attendance.json", "r") as file:
    attendance_records = json.load(file)

processor = PayrollProcessor()
payroll_results = processor.process(attendance_records)

exporter = CSVExporter()
success = exporter.export(payroll_results)

print("Attendance records:", len(attendance_records))
print("Payroll results:", len(payroll_results))

if success:
    print("Payroll report exported successfully.")
else:
    print("No payroll records to export.")