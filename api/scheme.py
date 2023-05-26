from typing import Any
import requests
import json

class API:
    def __init__(self, name: str, token: str | None, api_base_url: str) -> None:
        self.name = name
        self.token = token
        self.api_base_url = api_base_url

    def get_course(self, currency_from: str, currency_to: str) -> float | None:
        """
        Returns the course so you can buy currency_from for COURSE currency_to tokens.
        Usage example:
        get_course("BTC", "ETH") -> 25.0 # it means 1 btc = 25 eth at the moment
        """
        raise NotImplemented()

    def _request_get(self, endpoint: str, params: dict[str, Any]):
        try:
            """
            Service method to execute GET response. Returns JSON-object
            """
            req = requests.get(self.api_base_url + endpoint, params=params)
            return req.json()
        except json.JSONDecodeError as e:
            print("Error decoding JSON response:", e)
            return {}  # or handle the error in an appropriate way
    
    def _request_post(self, endpoint: str, body: dict[str, Any]):
        """
        Service method to execute GET response. Returns JSON-object
        """
        req = requests.post(self.api_base_url + endpoint, json=body)
        return req.json()
