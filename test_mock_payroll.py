
import json
import sys
import os
from datetime import date

from payroll import PayrollProcessor
from csv_exporter import CSVExporter


OUTPUT_FILE = "mock_payroll_report.csv"


def main():

    # Validate command-line arguments.
    if len(sys.argv) != 3:
        print("Usage: python test_mock_payroll.py YEAR MONTH")
        return 1

    try:
        year = int(sys.argv[1])
        month = int(sys.argv[2])

        # Validate that the requested year and month are valid.
        date(year, month, 1)

    except ValueError:
        print("Invalid year or month.")
        return 1

    # Load mock attendance records.
    try:
        with open("mock_attendance.json", "r", encoding="utf-8") as file:
            attendance_records = json.load(file)

    except FileNotFoundError:
        print("Error: mock_attendance.json was not found.")
        return 1

    except json.JSONDecodeError:
        print("Error: mock_attendance.json contains invalid JSON.")
        return 1

    # Select records belonging to the requested month.
    monthly_records = [
        record
        for record in attendance_records
        if record["attendance_date"].startswith(
            f"{year:04d}-{month:02d}"
        )
    ]

    # Handle months without attendance.
    if not monthly_records:

        month_name = date(year, month, 1).strftime("%B %Y")

        if os.path.exists(OUTPUT_FILE):
            os.remove(OUTPUT_FILE)
            print("Previous payroll report removed.")

        print(f"There were no attendance records for {month_name}.")
        return 0

    # Process monthly payroll.
    processor = PayrollProcessor()

    results = processor.process(
        attendance_records,
        year,
        month
    )

    if not results:
        print("No payroll results were generated.")
        return 1

    # Export payroll results.
    exporter = CSVExporter()

    export_success = exporter.export(
        results,
        OUTPUT_FILE
    )

    if not export_success:
        print("Payroll CSV export failed.")
        return 1

    print("Mock payroll CSV generated successfully.")
    print("Payroll month:", date(year, month, 1).strftime("%B %Y"))
    print("Employees processed:", len(results))
    print("Output file:", OUTPUT_FILE)

    return 0


if __name__ == "__main__":
    sys.exit(main())
