import requests

import config


class ZohoPeopleAPI:

    def __init__(self):
        self.base_url = config.ZOHO_PEOPLE_BASE_URL
        self.access_token = config.ZOHO_ACCESS_TOKEN

    def _get_headers(self):
        """
        Build the headers required by Zoho People.
        """
        return {
            "Authorization": f"Zoho-oauthtoken {self.access_token}",
            "Content-Type": "application/json"
        }

    def refresh_access_token(self):
        """
        Refresh the Zoho access token using the refresh token.
        """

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
        """
        Save the refreshed access token to the .env file.
        """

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

    def get_attendance(self, start_date=None, end_date=None):
        """
        Retrieve attendance records from Zoho People.

        start_date and end_date are optional.
        """

        url = self.base_url + config.ATTENDANCE_ENDPOINT

        params = {}

        if start_date:
            params["sdate"] = start_date

        if end_date:
            params["edate"] = end_date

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
        """
        Validate the response returned by Zoho People.
        """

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