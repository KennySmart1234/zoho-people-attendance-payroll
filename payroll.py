
from datetime import date, timedelta


class PayrollProcessor:

    def process(self, attendance_records):

        weekly_payroll = {}

        for record in attendance_records:

            employee_id = record["employee_id"]
            employee_name = record["employee_name"]
            attendance_date = date.fromisoformat(record["attendance_date"])

            week_start = attendance_date - timedelta(
                days=attendance_date.weekday()
            )

            week_end = week_start + timedelta(days=6)

            key = (employee_id, week_start)

            if key not in weekly_payroll:
                weekly_payroll[key] = {
                    "employee_id": employee_id,
                    "employee_name": employee_name,
                    "email": record.get("email", ""),
                    "department": record.get("department", ""),
                    "designation": record.get("designation", ""),
                    "week_start": week_start.isoformat(),
                    "week_end": week_end.isoformat(),
                    "total_hours": 0,
                    "incomplete_records": 0
                }

            if record["status"] == "incomplete":
                weekly_payroll[key]["incomplete_records"] += 1
            else:
                weekly_payroll[key]["total_hours"] += record["worked_hours"]

        results = []

        for summary in weekly_payroll.values():

            total_hours = summary["total_hours"]

            regular_hours = min(total_hours, 40)
            overtime_hours = max(total_hours - 40, 0)

            if summary["incomplete_records"] > 0:
                status = "REVIEW_REQUIRED"
            else:
                status = "READY"

            results.append({
                "employee_id": summary["employee_id"],
                "employee_name": summary["employee_name"],
                "email": summary["email"],
                "department": summary["department"],
                "designation": summary["designation"],
                "week_start": summary["week_start"],
                "week_end": summary["week_end"],
                "total_hours": round(total_hours, 2),
                "regular_hours": round(regular_hours, 2),
                "overtime_hours": round(overtime_hours, 2),
                "incomplete_records": summary["incomplete_records"],
                "payroll_status": status
            })

        return results
