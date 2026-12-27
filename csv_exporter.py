
import csv


class CSVExporter:

    def export(self, payroll_results, filename="payroll_report.csv"):

        if not payroll_results:
            return False

        fieldnames = [
            "employee_id",
            "employee_name",
            "email",
            "department",
            "designation",
            "week_start",
            "week_end",
            "total_hours",
            "regular_hours",
            "overtime_hours",
            "incomplete_records",
            "payroll_status"
        ]

        with open(filename, "w", newline="", encoding="utf-8") as file:

            writer = csv.DictWriter(file, fieldnames=fieldnames)

            writer.writeheader()
            writer.writerows(payroll_results)

        return True
