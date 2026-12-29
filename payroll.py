
from datetime import date, timedelta


class PayrollProcessor:

    def process(self, attendance_records, year, month):

        weekly_payroll = {}

        # First stage: calculate payroll separately for each week.
        for record in attendance_records:

            attendance_date = date.fromisoformat(
                record["attendance_date"]
            )

            # Include only attendance belonging to the requested month.
            if (
                attendance_date.year != year
                or attendance_date.month != month
            ):
                continue

            employee_id = record["employee_id"]

            week_start = max(
                date(year, month, 1),
                attendance_date - timedelta(days=attendance_date.weekday())
            )

            key = (employee_id, week_start)

            if key not in weekly_payroll:
                weekly_payroll[key] = {
                    "employee_id": employee_id,
                    "employee_name": record["employee_name"],
                    "department": record.get("department", ""),
                    "shift_worker": record.get("shift_worker", False),
                    "total_hours": 0,
                    "incomplete_records": 0
                }

            if record["status"] == "incomplete":
                weekly_payroll[key]["incomplete_records"] += 1
            else:
                weekly_payroll[key]["total_hours"] += record["worked_hours"]

        # Second stage: aggregate weekly calculations by employee.
        monthly_payroll = {}

        for summary in weekly_payroll.values():

            total_hours = summary["total_hours"]

            # Calculate overtime independently for each week.
            if summary["shift_worker"]:
                regular_hours = min(total_hours, 40)
                overtime_hours = max(total_hours - 40, 0)
            else:
                regular_hours = total_hours
                overtime_hours = 0

            employee_id = summary["employee_id"]

            if employee_id not in monthly_payroll:
                monthly_payroll[employee_id] = {
                    "employee_id": employee_id,
                    "employee_name": summary["employee_name"],
                    "department": summary["department"],
                    "total_hours": 0,
                    "regular_hours": 0,
                    "overtime_hours": 0,
                    "incomplete_records": 0
                }

            monthly = monthly_payroll[employee_id]

            monthly["total_hours"] += total_hours
            monthly["regular_hours"] += regular_hours
            monthly["overtime_hours"] += overtime_hours
            monthly["incomplete_records"] += summary["incomplete_records"]

        # Final stage: produce one monthly row per employee.
        results = []

        for summary in monthly_payroll.values():

            status = (
                "REVIEW_REQUIRED"
                if summary["incomplete_records"] > 0
                else "READY"
            )

            results.append({
                "employee_id": summary["employee_id"],
                "employee_name": summary["employee_name"],
                "department": summary["department"],
                "total_hours": round(summary["total_hours"], 2),
                "regular_hours": round(summary["regular_hours"], 2),
                "overtime_hours": round(summary["overtime_hours"], 2),
                "incomplete_records": summary["incomplete_records"],
                "payroll_status": status
            })

        return results
