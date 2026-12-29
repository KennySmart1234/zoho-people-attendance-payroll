
import sys
from calendar import monthrange
from datetime import datetime, timedelta

from zoho_people_api import ZohoPeopleAPI
from payroll import PayrollProcessor
from csv_exporter import CSVExporter


APPLICATION_START_YEAR = 2026


def get_month_dates(year, month):
    last_day = monthrange(year, month)[1]

    start_date = f"{year:04d}-{month:02d}-01"
    end_date = f"{year:04d}-{month:02d}-{last_day:02d}"

    return start_date, end_date


def normalize_attendance(entries, employee):
    normalized_records = []

    for entry in entries:
        check_in = entry.get("checkIn")
        check_out = entry.get("checkOut")

        attendance_date = entry.get("attendance_date")

        check_in_time = None
        check_out_time = None

        if check_in and check_in != "-":
            check_in_time = datetime.strptime(
                check_in,
                "%d-%b-%Y - %I:%M %p"
            )

            if not attendance_date:
                attendance_date = check_in_time.date().isoformat()

        if check_out and check_out != "-":
            check_out_time = datetime.strptime(
                check_out,
                "%d-%b-%Y - %I:%M %p"
            )

            if not attendance_date:
                attendance_date = check_out_time.date().isoformat()

        # A date is required to retain an attendance record.
        if not attendance_date:
            continue

        if check_in_time and check_out_time:
            worked_hours = (
                check_out_time - check_in_time
            ).total_seconds() / 3600

            status = "complete"
        else:
            worked_hours = 0
            status = "incomplete"

        normalized_records.append({
            "employee_id": employee["employee_id"],
            "employee_name": employee["employee_name"],
            "email": employee["email"],
            "department": employee["department"],
            "designation": employee["designation"],
            "attendance_date": attendance_date,
            "check_in": check_in,
            "check_out": check_out,
            "worked_hours": worked_hours,
            "status": status
        })

    return normalized_records


def process_month(year, month):
    start_date, end_date = get_month_dates(year, month)

    start = datetime.strptime(start_date, "%Y-%m-%d").date()
    end = datetime.strptime(end_date, "%Y-%m-%d").date()

    api = ZohoPeopleAPI()
    employees = api.get_active_employees()

    normalized_records = []

    for employee in employees:
        if employee.get("role") != "Team member":
            continue

        current_date = start

        while current_date <= end:
            date_string = current_date.isoformat()

            attendance_data = api.get_attendance(
                start_date=date_string,
                email_id=employee["email"]
            )

            entries = attendance_data.get("entries", [])

            for entry in entries:
                entry = entry.copy()

                entry["attendance_date"] = date_string

                employee_records = normalize_attendance(
                    [entry],
                    employee
                )

                normalized_records.extend(employee_records)

            current_date += timedelta(days=1)

    if not normalized_records:
        raise SystemExit(
            f"There were no attendance records for "
            f"{datetime(year, month, 1).strftime('%B %Y')}."
        )

    processor = PayrollProcessor()

    payroll_results = processor.process(
        normalized_records,
        year,
        month
    )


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
            f"Year cannot be earlier than "
            f"{APPLICATION_START_YEAR}."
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
