import sys
import types

sys.modules["zoho_people_api"] = types.SimpleNamespace(
    ZohoPeopleAPI=None
)

from attendance_payroll import normalize_attendance


employee = {
    "employee_id": "LFR002",
    "employee_name": "Praise Mandick",
    "email": "praise@example.com",
    "department": "Engineering",
    "designation": "Software Engineer"
}


entries = [
    # Complete attendance
    {
        "checkIn": "17-Dec-2026 - 09:00 AM",
        "checkOut": "17-Dec-2026 - 05:00 PM",
        "attendance_date": "2026-12-17"
    },

    # Missing check-out
    {
        "checkIn": "18-Dec-2026 - 09:00 AM",
        "checkOut": "-",
        "attendance_date": "2026-12-18"
    },

    # Missing check-in
    {
        "checkIn": "-",
        "checkOut": "19-Dec-2026 - 05:00 PM",
        "attendance_date": "2026-12-19"
    },

    # No attendance date or timestamps
    {
        "checkIn": "-",
        "checkOut": "-"
    }
]


normalized_records = normalize_attendance(entries, employee)


assert len(normalized_records) == 3

assert normalized_records[0]["status"] == "complete"
assert normalized_records[0]["worked_hours"] == 8.0

assert normalized_records[1]["status"] == "incomplete"
assert normalized_records[1]["worked_hours"] == 0

assert normalized_records[2]["status"] == "incomplete"
assert normalized_records[2]["worked_hours"] == 0

assert normalized_records[2]["attendance_date"] == "2026-12-19"

assert normalized_records[0]["department"] == "Engineering"
assert normalized_records[0]["employee_id"] == "LFR002"

print("Attendance normalization test passed.")
print("Complete records: 1")
print("Incomplete records: 2")
print("Records without attendance date skipped: 1")
print("Employee metadata preservation: passed")