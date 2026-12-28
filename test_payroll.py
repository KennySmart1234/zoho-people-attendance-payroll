
from payroll import PayrollProcessor


def create_record(employee_id, employee_name, department,
                 attendance_date, worked_hours, status="complete"):

    return {
        "employee_id": employee_id,
        "employee_name": employee_name,
        "department": department,
        "attendance_date": attendance_date,
        "worked_hours": worked_hours,
        "status": status
    }


attendance_records = []

# Week 1: 45 hours (40 regular + 5 overtime).
for day in range(1, 6):
    attendance_records.append(
        create_record(
            "LFR001",
            "Kenny Olatunji",
            "Engineering",
            f"2026-12-{day:02d}",
            9
        )
    )

# Week 2: 35 hours (all regular).
for day in range(7, 12):
    attendance_records.append(
        create_record(
            "LFR001",
            "Kenny Olatunji",
            "Engineering",
            f"2026-12-{day:02d}",
            7
        )
    )

# Incomplete attendance record.
attendance_records.append(
    create_record(
        "LFR001",
        "Kenny Olatunji",
        "Engineering",
        "2026-12-12",
        0,
        "incomplete"
    )
)

# January attendance must not appear in December payroll.
attendance_records.append(
    create_record(
        "LFR001",
        "Kenny Olatunji",
        "Engineering",
        "2027-01-01",
        8
    )
)

processor = PayrollProcessor()
results = processor.process(attendance_records, 2026, 12)

assert len(results) == 1, "Expected one monthly employee record."

result = results[0]

assert result["total_hours"] == 80
assert result["regular_hours"] == 75
assert result["overtime_hours"] == 5
assert result["incomplete_records"] == 1
assert result["payroll_status"] == "REVIEW_REQUIRED"
assert result["department"] == "Engineering"

print("Monthly payroll test passed.")
print("-" * 40)
print("Employee:", result["employee_name"])
print("Department:", result["department"])
print("Total hours:", result["total_hours"])
print("Regular hours:", result["regular_hours"])
print("Overtime hours:", result["overtime_hours"])
print("Incomplete records:", result["incomplete_records"])
print("Payroll status:", result["payroll_status"])
