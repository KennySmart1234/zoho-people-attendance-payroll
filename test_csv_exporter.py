
import json
from payroll import PayrollProcessor
from csv_exporter import CSVExporter


with open("mock_attendance.json", "r") as file:
    attendance_records = json.load(file)


processor = PayrollProcessor()
payroll_results = processor.process(attendance_records)

exporter = CSVExporter()
exporter.export(payroll_results)

print("CSV export test completed.")
