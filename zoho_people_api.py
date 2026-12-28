from datetime import datetime

import requests

import config


class ZohoPeopleAPI:

    def __init__(self):
        self.base_url = config.ZOHO_PEOPLE_BASE_URL
        self.access_token = config.ZOHO_ACCESS_TOKEN

    def _get_headers(self):

        return {
            "Authorization": f"Zoho-oauthtoken {self.access_token}",
            "Content-Type": "application/json"
        }

    def refresh_access_token(self):

        response = requests.post(
            "https://accounts.zoho.com/oauth/v2/token",
            params={
                "refresh_token": config.ZOHO_REFRESH_TOKEN,
                "client_id": config.ZOHO_CLIENT_ID,
                "client_secret": config.ZOHO_CLIENT_SECRET,
                "grant_type": "refresh_token"
            },
            timeout=config.REQUEST_TIMEOUT
        )

        if response.status_code != 200:
            raise RuntimeError(
                f"Zoho OAuth token refresh failed: "
                f"HTTP {response.status_code}"
            )

        data = response.json()

        if "access_token" not in data:
            raise RuntimeError(
                "Zoho OAuth response did not contain an access token."
            )

        self.access_token = data["access_token"]

        self._save_access_token()

        return self.access_token

    def _save_access_token(self):

        with open(".env", "r") as file:
            lines = file.readlines()

        updated_lines = []

        for line in lines:
            if line.startswith("ZOHO_ACCESS_TOKEN="):
                updated_lines.append(
                    f"ZOHO_ACCESS_TOKEN={self.access_token}\n"
                )
            else:
                updated_lines.append(line)

        with open(".env", "w") as file:
            file.writelines(updated_lines)

    def get_attendance(self, start_date=None, end_date=None, email_id=None):

        url = self.base_url + config.ATTENDANCE_ENDPOINT

        params = {}

        if start_date:
            date_value = datetime.strptime(
                start_date,
                "%Y-%m-%d"
            ).strftime("%d-%b-%Y")
            params["date"] = date_value

        if email_id:
            params["emailId"] = email_id

        try:
            response = requests.get(
                url,
                headers=self._get_headers(),
                params=params,
                timeout=config.REQUEST_TIMEOUT
            )

        except requests.exceptions.Timeout:
            raise RuntimeError(
                "Zoho People API request timed out."
            )

        except requests.exceptions.RequestException as error:
            raise RuntimeError(
                f"Unable to connect to Zoho People API: {error}"
            )

        if response.status_code == 401:
            self.refresh_access_token()

            try:
                response = requests.get(
                    url,
                    headers=self._get_headers(),
                    params=params,
                    timeout=config.REQUEST_TIMEOUT
                )

            except requests.exceptions.Timeout:
                raise RuntimeError(
                    "Zoho People API request timed out."
                )

            except requests.exceptions.RequestException as error:
                raise RuntimeError(
                    f"Unable to connect to Zoho People API: {error}"
                )

        if response.status_code != 200:
            raise RuntimeError(
                f"Zoho People API returned HTTP {response.status_code}: "
                f"{response.text}"
            )

        try:
            data = response.json()

        except ValueError:
            raise RuntimeError(
                "Zoho People API returned an invalid JSON response."
            )

        self._validate_response(data)

        return data

    def _validate_response(self, data):

        if not isinstance(data, dict):
            raise RuntimeError(
                "Zoho People API returned an unexpected response format."
            )

        response_data = data.get("response")

        if isinstance(response_data, dict):

            errors = response_data.get("errors")

            if errors:
                error_code = errors.get("code", "Unknown")
                error_message = errors.get(
                    "message",
                    "Unknown Zoho People API error."
                )

                raise RuntimeError(
                    f"Zoho People API error {error_code}: "
                    f"{error_message}"
                )


    def get_employees(self):
        url = self.base_url + "/forms/employee/getRecords"

        try:
            response = requests.get(
                url,
                headers=self._get_headers(),
                timeout=config.REQUEST_TIMEOUT
            )

        except requests.exceptions.Timeout:
            raise RuntimeError(
                "Zoho People employee API request timed out."
            )

        except requests.exceptions.RequestException as error:
            raise RuntimeError(
                f"Unable to connect to Zoho People employee API: {error}"
            )

        if response.status_code == 401:
            self.refresh_access_token()

            try:
                response = requests.get(
                    url,
                    headers=self._get_headers(),
                    timeout=config.REQUEST_TIMEOUT
                )

            except requests.exceptions.Timeout:
                raise RuntimeError(
                    "Zoho People employee API request timed out."
                )

            except requests.exceptions.RequestException as error:
                raise RuntimeError(
                    f"Unable to connect to Zoho People employee API: {error}"
                )

        if response.status_code != 200:
            raise RuntimeError(
                f"Zoho People employee API returned HTTP "
                f"{response.status_code}: {response.text}"
            )

        try:
            data = response.json()

        except ValueError:
            raise RuntimeError(
                "Zoho People employee API returned an invalid JSON response."
            )

        self._validate_response(data)

        return data

    def get_active_employees(self):
        data = self.get_employees()

        employees = []

        response_data = data.get("response", {})
        results = response_data.get("result", [])

        for result in results:
            for records in result.values():
                for employee in records:

                    if employee.get("Employeestatus") != "Active":
                        continue

                    employee_id = employee.get("EmployeeID", "")
                    email = employee.get("EmailID", "")
                    first_name = employee.get("FirstName", "")
                    last_name = employee.get("LastName", "")
                    department = employee.get("Department", "")
                    designation = employee.get("Designation", "")
                    role = employee.get("Role", "")

                    if not employee_id or not email:
                        continue

                    employees.append({
                        "employee_id": employee_id,
                        "employee_name": f"{first_name} {last_name}".strip(),
                        "email": email,
                        "department": department,
                        "designation": designation,
                        "role": role
                    })

        return employees