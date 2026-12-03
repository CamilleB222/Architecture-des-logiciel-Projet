from twilioAlerte import TwilioAlerte
from PIL.Image import Image
from datetime import datetime
import boto3
from botocore.client import Config
import io
import traceback

class TwilioMMSAlerte(TwilioAlerte):
    from_number : str
    to_number : str

    def __init__(
        self,
        account_sid: str,
        api_key_sid: str,
        api_key_secret: str,
        from_number: str,
        to_number: str,
        bucket_nom: str | None = None,
        bucket_access_key: str | None = None,
        bucket_secret_key: str | None = None,
        bucket_endpoint_url: str | None = None,
        bucket_region_name: str | None = "garage",
    ) -> None:
        base_url = (
            f"https://api.twilio.com/2010-04-01/Accounts/{account_sid}/Messages.json"
        )
        super().__init__(account_sid, api_key_sid, api_key_secret, base_url)

        self.from_number = from_number
        self.to_number = to_number

        # Configuration S3 optionnelle si pas fornie n'envoie pas l'image
        self.bucket_nom = bucket_nom
        self.bucket_access_key = bucket_access_key
        self.bucket_secret_key = bucket_secret_key
        self.bucket_endpoint_url = bucket_endpoint_url
        self.bucket_region_name = bucket_region_name or "garage"

    def _televerser_image_s3(
        self,
        image: Image,
        nom_bucket: str,
        access_key: str,
        secret_key: str,
        endpoint_url: str | None = None,
        region_name: str = "auto",
        expiration_secondes: int = 300,
    ) -> str | None:
        # Créer la connection aux client s3
        s3 = boto3.client(
            "s3",
            endpoint_url=endpoint_url,
            aws_access_key_id=access_key,
            aws_secret_access_key=secret_key,
            region_name=region_name,
            config=Config(signature_version="s3v4"),
        )

        # Convertir l'image PIL en octets JPEG en mémoire
        buffer = io.BytesIO()
        if image.mode in ("RGBA", "P"):
            image = image.convert("RGB")
        image.save(buffer, format="JPEG", quality=85)
        buffer.seek(0)

        #Nom unique de l'objet dans le bucket
        nom_objet = f"alertes/capture_{datetime.now():%Y%m%d_%H%M%S_%f}.jpg"

        # Envoie de l'image dans le s3
        s3.upload_fileobj(
            Fileobj=buffer,
            Bucket=nom_bucket,
            Key=nom_objet,
            ExtraArgs={"ContentType": "image/jpeg"},
        )

        # 5. Générer une URL pour twilio
        url_presignee = s3.generate_presigned_url(
            ClientMethod="get_object",
            Params={"Bucket": nom_bucket, "Key": nom_objet},
            ExpiresIn=expiration_secondes,
        )

        return url_presignee


    def generer_alerte(self, image : Image, nom_camera : str, emplacement : str) -> bool:

        if self.bucket_nom and self.bucket_access_key and self.bucket_secret_key:
            try:
                url_image = self._televerser_image_s3(image, self.bucket_nom, self.bucket_access_key, self.bucket_secret_key, self.bucket_endpoint_url, self.bucket_region_name)
            except Exception as e:
                print(f"Type exact   : {type(e).__module__}.{type(e).__name__}")
                print(f"Message      : {e}")
                traceback.print_exc()
                url_image = None
        else:
            url_image = None

        horodatage = datetime.now().strftime("%Y-%m-%d à %H:%M:%S")
        base_msg = (
            f"[Alerte Sécurité] Activité sur {nom_camera} ({emplacement}) le"
            f" {horodatage}."
        )

        if url_image is not None:
            message_texte = f"{base_msg} Capture ci-jointe."
        else:
            message_texte = f"{base_msg} Consultez vos courriels pour la capture."

        self.payload = {
            "From": self.from_number,
            "To": self.to_number,
            "Body": message_texte,
        }

        # Si un S3 est configuré et qu'une URL d'image est fournie -> bascule en MMS
        if url_image is not None:
            self.payload["MediaUrl"] = url_image
        
        return True

    def envoyer_alerte(self) -> bool:
        if self.payload is None:
            return False
        
        response = self.session.post(self.base_url, data=self.payload)

        if response.status_code <= 200 or response.status_code >= 300:
            return False

        self.payload = None
        return True