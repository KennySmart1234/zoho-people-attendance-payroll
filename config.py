import os

from dotenv import load_dotenv


load_dotenv()


ZOHO_ACCESS_TOKEN = os.getenv("ZOHO_ACCESS_TOKEN")
ZOHO_REFRESH_TOKEN = os.getenv("ZOHO_REFRESH_TOKEN")
ZOHO_API_DOMAIN = os.getenv("ZOHO_API_DOMAIN")
ZOHO_CLIENT_ID = os.getenv("ZOHO_CLIENT_ID")
ZOHO_CLIENT_SECRET = os.getenv("ZOHO_CLIENT_SECRET")


ZOHO_PEOPLE_BASE_URL = f"{ZOHO_API_DOMAIN}/people/api"

ATTENDANCE_ENDPOINT = "/attendance/getAttendanceEntries"

REQUEST_TIMEOUT = 30


if not ZOHO_ACCESS_TOKEN:
    raise ValueError("ZOHO_ACCESS_TOKEN is not set in the .env file")

if not ZOHO_API_DOMAIN:
    raise ValueError("ZOHO_API_DOMAIN is not set in the .env file")