import os
import json
import time
import hmac
import base64
import hashlib
import uuid
import requests
from urllib.parse import quote
from dotenv import load_dotenv

load_dotenv()

class NetSuiteService:
    def __init__(self):
        self.consumer_key = os.getenv("NETSUITE_CONSUMER_KEY")
        self.consumer_secret = os.getenv("NETSUITE_CONSUMER_SECRET")
        self.token_id = os.getenv("NETSUITE_TOKEN_ID")
        self.token_secret = os.getenv("NETSUITE_TOKEN_SECRET")
        self.realm = os.getenv("NETSUITE_REALM")
        self.rest_url = os.getenv("NETSUITE_REST_URL")

    def _get_oauth1_header(self, method, url):
        nonce = uuid.uuid4().hex
        timestamp = str(int(time.time()))
        base_url = url.split("?")[0]

        params = {
            "oauth_consumer_key": self.consumer_key,
            "oauth_token": self.token_id,
            "oauth_signature_method": "HMAC-SHA256",
            "oauth_timestamp": timestamp,
            "oauth_nonce": nonce,
            "oauth_version": "1.0",
            "realm": self.realm,
        }

        base_string = "&".join([
            method.upper(),
            quote(base_url, safe=''),
            quote("&".join(f"{quote(k)}={quote(v)}" for k, v in sorted(params.items())), safe='')
        ])

        signing_key = f"{quote(self.consumer_secret)}&{quote(self.token_secret)}"
        signature = base64.b64encode(
            hmac.new(signing_key.encode(), base_string.encode(), hashlib.sha256).digest()
        ).decode()

        params["oauth_signature"] = signature

        auth_header = "OAuth " + ", ".join(
            f'{k}="{quote(v)}"' for k, v in params.items() if k != "realm"
        ) + f', realm="{self.realm}"'

        return {"Authorization": auth_header, "Content-Type": "application/json"}

    def create_sales_order(self, so_json_str):
        try:
            headers = self._get_oauth1_header("POST", self.rest_url)
            print("📡 Sending request to NetSuite...")

            response = requests.post(self.rest_url, headers=headers, data=so_json_str)

            if response.status_code == 201:
                print("✅ Sales Order created in NetSuite!")
                print(response.json())
            else:
                print(f"❌ NetSuite Error [{response.status_code}]:")
                print(response.text)

        except Exception as e:
            print("🔥 NetSuite API call failed:")
            print(e)
