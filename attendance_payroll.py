import sys
from calendar import monthrange
from datetime import datetime

from zoho_people_api import ZohoPeopleAPI
from payroll import PayrollProcessor
from csv_exporter import CSVExporter


APPLICATION_START_YEAR = 2026


def get_month_dates(year, month):
    last_day = monthrange(year, month)[1]

    start_date = f"{year:04d}-{month:02d}-01"
    end_date = f"{year:04d}-{month:02d}-{last_day:02d}"

    return start_date, end_date


def normalize_attendance(entries):
    normalized_records = []

    for entry in entries:
        check_in = entry.get("checkIn")
        check_out = entry.get("checkOut")

        if check_in in (None, "-") or check_out in (None, "-"):
            continue

        check_in_time = datetime.fromisoformat(check_in)
        check_out_time = datetime.fromisoformat(check_out)

        worked_hours = (
            check_out_time - check_in_time
        ).total_seconds() / 3600

        normalized_records.append({
            "employee_id": entry.get("employeeId", ""),
            "employee_name": entry.get("employeeName", ""),
            "attendance_date": check_in_time.date().isoformat(),
            "check_in": check_in,
            "check_out": check_out,
            "worked_hours": worked_hours,
            "status": "complete"
        })

    return normalized_records


def process_month(year, month):
    start_date, end_date = get_month_dates(year, month)

    api = ZohoPeopleAPI()

    attendance_data = api.get_attendance(
        start_date=start_date,
        end_date=end_date
    )

    entries = attendance_data.get("entries", [])

    normalized_records = normalize_attendance(entries)

    processor = PayrollProcessor()

    payroll_results = processor.process(normalized_records)

    exporter = CSVExporter()

    exporter.export(payroll_results)

    return payroll_results


def get_requested_month():
    today = datetime.now()

    if len(sys.argv) == 1:
        return today.year, today.month

    if len(sys.argv) != 3:
        raise SystemExit(
            "Usage: python attendance_payroll.py [YEAR MONTH]"
        )

    try:
        year = int(sys.argv[1])
        month = int(sys.argv[2])
    except ValueError:
        raise SystemExit("Year and month must be numbers.")

    if year < APPLICATION_START_YEAR:
        raise SystemExit(
            f"Year cannot be earlier than {APPLICATION_START_YEAR}."
        )

    if month < 1 or month > 12:
        raise SystemExit("Month must be between 1 and 12.")

    requested_date = (year, month)
    current_date = (today.year, today.month)

    if requested_date > current_date:
        raise SystemExit(
            "You cannot request attendance for a future month."
        )

    return year, month


if __name__ == "__main__":
    year, month = get_requested_month()
    process_month(year, month)