
from payroll import PayrollProcessor


def create_record(
    employee_id,
    employee_name,
    department,
    attendance_date,
    worked_hours,
    status="complete",
    shift_worker=False
):
    return {
        "employee_id": employee_id,
        "employee_name": employee_name,
        "department": department,
        "attendance_date": attendance_date,
        "worked_hours": worked_hours,
        "status": status,
        "shift_worker": shift_worker
    }


attendance_records = []

# Employee 1: Kenny Olatunji
# Shift worker.
# Week 1: 45 hours (40 regular + 5 overtime).
for day in range(1, 6):
    attendance_records.append(
        create_record(
            "LFR001",
            "Kenny Olatunji",
            "Engineering",
            f"2026-12-{day:02d}",
            9,
            shift_worker=True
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
            7,
            shift_worker=True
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
        status="incomplete",
        shift_worker=True
    )
)

# January attendance must not appear in December payroll.
attendance_records.append(
    create_record(
        "LFR001",
        "Kenny Olatunji",
        "Engineering",
        "2027-01-01",
        8,
        shift_worker=True
    )
)


# Employee 2: Jane Doe
# Non-shift worker.
# 40 hours (all regular).
for day in range(1, 6):
    attendance_records.append(
        create_record(
            "LFR002",
            "Jane Doe",
            "Technical Support",
            f"2026-12-{day:02d}",
            8,
            shift_worker=False
        )
    )


# Employee 3: Alex Smith
# Non-shift worker.
# Decimal-hour calculation: 8.5 + 7.25 = 15.75 hours.
attendance_records.extend([
    create_record(
        "LFR003",
        "Alex Smith",
        "Engineering",
        "2026-12-14",
        8.5,
        shift_worker=False
    ),
    create_record(
        "LFR003",
        "Alex Smith",
        "Engineering",
        "2026-12-15",
        7.25,
        shift_worker=False
    )
])


# Employee 4: Sam Brown
# Non-shift worker.
# November 30 attendance must not count in December payroll.
attendance_records.extend([
    create_record(
        "LFR004",
        "Sam Brown",
        "Implementation",
        "2026-11-30",
        9,
        shift_worker=False
    ),
    create_record(
        "LFR004",
        "Sam Brown",
        "Implementation",
        "2026-12-01",
        9,
        shift_worker=False
    ),
    create_record(
        "LFR004",
        "Sam Brown",
        "Implementation",
        "2026-12-02",
        9,
        shift_worker=False
    ),
    create_record(
        "LFR004",
        "Sam Brown",
        "Implementation",
        "2026-12-03",
        9,
        shift_worker=False
    )
])


# Process December 2026 payroll.
processor = PayrollProcessor()
results = processor.process(attendance_records, 2026, 12)


# Verify that all four employees have separate monthly records.
assert len(results) == 4, "Expected four monthly employee records."


# Employee 1: Kenny Olatunji
kenny_result = next(
    result for result in results
    if result["employee_id"] == "LFR001"
)

assert kenny_result["total_hours"] == 80
assert kenny_result["regular_hours"] == 75
assert kenny_result["overtime_hours"] == 5
assert kenny_result["incomplete_records"] == 1
assert kenny_result["payroll_status"] == "REVIEW_REQUIRED"
assert kenny_result["department"] == "Engineering"


# Employee 2: Jane Doe
jane_result = next(
    result for result in results
    if result["employee_id"] == "LFR002"
)

assert jane_result["total_hours"] == 40
assert jane_result["regular_hours"] == 40
assert jane_result["overtime_hours"] == 0
assert jane_result["incomplete_records"] == 0
assert jane_result["payroll_status"] == "READY"
assert jane_result["department"] == "Technical Support"


# Employee 3: Alex Smith
alex_result = next(
    result for result in results
    if result["employee_id"] == "LFR003"
)

assert alex_result["total_hours"] == 15.75
assert alex_result["regular_hours"] == 15.75
assert alex_result["overtime_hours"] == 0
assert alex_result["incomplete_records"] == 0
assert alex_result["payroll_status"] == "READY"


# Employee 4: Sam Brown
# Only December attendance should be included.
sam_result = next(
    result for result in results
    if result["employee_id"] == "LFR004"
)

assert sam_result["total_hours"] == 27
assert sam_result["regular_hours"] == 27
assert sam_result["overtime_hours"] == 0
assert sam_result["incomplete_records"] == 0
assert sam_result["payroll_status"] == "READY"
assert sam_result["department"] == "Implementation"


# Display test results.
print("Monthly payroll test passed.")
print("-" * 40)

for result in results:
    print("Employee:", result["employee_name"])
    print("Department:", result["department"])
    print("Total hours:", result["total_hours"])
    print("Regular hours:", result["regular_hours"])
    print("Overtime hours:", result["overtime_hours"])
    print("Incomplete records:", result["incomplete_records"])
    print("Payroll status:", result["payroll_status"])
    print("-" * 40)

print("Shift-worker overtime calculation: passed.")
print("Non-shift-worker calculation: passed.")
print("Month-boundary calculation: passed.")
