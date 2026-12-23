
import json
from payroll import PayrollProcessor

with open("mock_attendance.json", "r") as file:
    attendance_records = json.load(file)

processor = PayrollProcessor()

results = processor.process(attendance_records)

for result in results:
    print("-" * 50)
    print("Employee:", result["employee_name"])
    print("Week:", result["week_start"], "to", result["week_end"])
    print("Total Hours:", result["total_hours"])
    print("Regular Hours:", result["regular_hours"])
    print("Overtime Hours:", result["overtime_hours"])
    print("Incomplete Records:", result["incomplete_records"])
    print("Payroll Status:", result["payroll_status"])

print("\nPayroll processing completed.")
