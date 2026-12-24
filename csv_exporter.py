
import csv


class CSVExporter:

    def export(self, payroll_results, filename="payroll_report.csv"):

        if not payroll_results:
            print("No payroll records to export.")
            return

        fieldnames = [
            "employee_id",
            "employee_name",
            "week_start",
            "week_end",
            "total_hours",
            "regular_hours",
            "overtime_hours",
            "incomplete_records",
            "payroll_status"
        ]

        with open(filename, "w", newline="") as file:

            writer = csv.DictWriter(file, fieldnames=fieldnames)

            writer.writeheader()
            writer.writerows(payroll_results)

        print(f"Payroll report exported successfully: {filename}")
