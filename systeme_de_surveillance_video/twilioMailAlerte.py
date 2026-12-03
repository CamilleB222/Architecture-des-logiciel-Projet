from twilioAlerte import TwilioAlerte
import requests
from requests.auth import HTTPBasicAuth
from pathlib import Path
from string import Template
from datetime import datetime
from PIL.Image import Image
import base64
import io
import requests

class TwilioMailAlerte(TwilioAlerte):
    from_mail : str
    from_name : str
    to_mail : str
    to_name : str


    def __init__(self, account_sid : str, api_key_sid : str, api_key_secret : str, from_mail : str, from_name : str, to_mail : str, to_name : str) -> None:
        base_url = "https://comms.twilio.com/v1/Emails"
        super().__init__(account_sid, api_key_sid, api_key_secret, base_url)
        self.from_mail = from_mail
        self.from_name = from_name
        self.to_mail = to_mail
        self.to_name = to_name

    def _generer_corps_html(self, donnees: dict) -> str:

        chemin_template = Path(__file__).resolve().parent / "alerte_template.html"
        contenu_brut = chemin_template.read_text(encoding="utf-8")
        template = Template(contenu_brut)
        return template.safe_substitute(donnees)


    def generer_alerte(self, image : Image, nom_camera : str, emplacement : str) -> bool:

        corps_html = self._generer_corps_html({
            "nom_camera": nom_camera,
            "emplacement": emplacement,
            "date_heure": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        })

        buffer = io.BytesIO()
        if image.mode in ("RGBA", "P"):
            image = image.convert("RGB")
        image.save(buffer, format="JPEG", quality=85)

        contenu_b64 = base64.b64encode(buffer.getvalue()).decode("utf-8")
        
        self.payload = {
            "from" : {
                "address": self.from_mail,
                "name": self.from_name
            },
            "to": [
                {
                    "address": self.to_mail,
                    "name": self.to_name
                }
            ],
            "content": {
                "subject": f"Détection de mouvement : Caméra {nom_camera} à {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}",
                "html": corps_html,
                "attachments": [{
                "filename": "Detection.jpeg",
                "contentType": "image/jpeg",
                "content": contenu_b64,
                }],
            }
        }
        
        return True

    def envoyer_alerte(self) -> bool:
        if self.payload is None:
            return False
        
        response = self.session.post(self.base_url, json=self.payload)

        if response.status_code <= 200 or response.status_code >= 300:
            return False

        self.payload = None
        return True