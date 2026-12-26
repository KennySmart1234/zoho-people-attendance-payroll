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


def normalize_attendance(entries, employee):
    normalized_records = []

    for entry in entries:
        check_in = entry.get("checkIn")
        check_out = entry.get("checkOut")

        # If check-in is missing, we cannot calculate the
        # attendance date from the check-in timestamp.
        # Skip it for now because PayrollProcessor requires
        # a valid attendance_date.
        if not check_in or check_in == "-":
            continue

        check_in_time = datetime.strptime(
            check_in,
            "%d-%b-%Y - %I:%M %p"
        )

        if check_out and check_out != "-":

            check_out_time = datetime.strptime(
                check_out,
                "%d-%b-%Y - %I:%M %p"
            )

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
            "attendance_date": check_in_time.date().isoformat(),
            "check_in": check_in,
            "check_out": check_out,
            "worked_hours": worked_hours,
            "status": status
        })

    return normalized_records


def process_month(year, month):
    start_date, end_date = get_month_dates(year, month)

    api = ZohoPeopleAPI()

    employees = api.get_active_employees()

    normalized_records = []

    for employee in employees:
        if employee.get("role") != "Team member":
            continue

        attendance_data = api.get_attendance(
            start_date=start_date,
            end_date=end_date,
            email_id=employee["email"]
        )

        entries = attendance_data.get("entries", [])

        filtered_entries = []

        for entry in entries:
            check_in = entry.get("checkIn")

            if not check_in or check_in == "-":
                continue

            check_in_date = datetime.strptime(
                check_in,
                "%d-%b-%Y - %I:%M %p"
            ).date()

            if (
                    check_in_date.year == year
                    and check_in_date.month == month
            ):
                filtered_entries.append(entry)

        employee_records = normalize_attendance(
            filtered_entries,
            employee
        )

        normalized_records.extend(employee_records)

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