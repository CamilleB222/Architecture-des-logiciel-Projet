from serviceAlerte import ServiceAlerte
from abc import ABC, abstractmethod
import requests
from requests.auth import HTTPBasicAuth

class TwilioAlerte(ServiceAlerte, ABC):
    session : requests.Session
    payload : dict | None
    base_url : str
    account_sid : str
    api_key_sid : str
    api_key_secret : str

    def __init__(self, account_sid : str, api_key_sid : str, api_key_secret : str, base_url : str) -> None:
        super().__init__()
        self.account_sid = account_sid
        self.api_key_sid = api_key_sid
        self.api_key_secret = api_key_secret
        self.base_url = base_url
        self.payload = None
        self.session = requests.Session()
        self.session.auth = HTTPBasicAuth(api_key_sid, api_key_secret)