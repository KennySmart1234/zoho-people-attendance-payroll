import sys
import types

sys.modules["zoho_people_api"] = types.SimpleNamespace(
    ZohoPeopleAPI=None
)

from attendance_payroll import normalize_attendance


entries = [
    {
        "employeeId": "LFR002",
        "employeeName": "Praise Mandick",
        "checkIn": "2026-12-17T07:00:00+01:00",
        "checkOut": "-"
    }
]

normalized_records = normalize_attendance(entries)

print("Input records:", len(entries))
print("Normalized records:", len(normalized_records))