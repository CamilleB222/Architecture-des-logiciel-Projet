import twilioMMSAlerte
from twilioMMSAlerte import TwilioMMSAlerte
from serviceAlerte import ServiceAlerte

import pytest
from unittest.mock import MagicMock
from datetime import datetime
from PIL import Image


class TestTwilioMMSAlerte:

    @pytest.fixture
    def alerte_sms(self):
        """Instance sans configuration S3 (mode SMS uniquement)."""
        instance = TwilioMMSAlerte(
            account_sid="AC123",
            api_key_sid="SK123",
            api_key_secret="secret",
            from_number="+15550001111",
            to_number="+15550002222",
        )
        instance.session = MagicMock()
        return instance

    @pytest.fixture
    def alerte_mms(self):
        """Instance avec configuration S3 complète (mode MMS)."""
        instance = TwilioMMSAlerte(
            account_sid="AC123",
            api_key_sid="SK123",
            api_key_secret="secret",
            from_number="+15550001111",
            to_number="+15550002222",
            bucket_nom="mon-bucket",
            bucket_access_key="cle_acces",
            bucket_secret_key="cle_secrete",
            bucket_endpoint_url="https://s3.garage.local",
            bucket_region_name="garage",
        )
        instance.session = MagicMock()
        return instance

    def test_heritage_service_alerte(self, alerte_sms):
        assert isinstance(alerte_sms, ServiceAlerte) is True

    def test_generer_alerte_sans_s3_mode_sms(self, alerte_sms, monkeypatch):
        date_fixe = datetime(2026, 12, 15, 17, 20, 0)

        class FauxDatetime:
            @classmethod
            def now(cls):
                return date_fixe

        monkeypatch.setattr(twilioMMSAlerte, "datetime", FauxDatetime)

        image_test = Image.new("RGB", (20, 20), color=(255, 0, 0))
        resultat = alerte_sms.generer_alerte(image_test, "Caméra 1", "Entrée")

        assert resultat is True
        assert alerte_sms.payload == {
            "From": "+15550001111",
            "To": "+15550002222",
            "Body": "[Alerte Sécurité] Activité sur Caméra 1 (Entrée) le 2026-12-15 à 17:20:00. Consultez vos courriels pour la capture.",
        }
        assert "MediaUrl" not in alerte_sms.payload

    def test_generer_alerte_avec_s3_mode_mms(self, alerte_mms, monkeypatch):
        date_fixe = datetime(2026, 12, 15, 17, 20, 0, 123456)

        class FauxDatetime:
            @classmethod
            def now(cls):
                return date_fixe

        monkeypatch.setattr(twilioMMSAlerte, "datetime", FauxDatetime)

        # Mocker boto3.client et ses méthodes upload_fileobj / generate_presigned_url
        mock_s3 = MagicMock()
        mock_s3.generate_presigned_url.return_value = "https://s3.garage.local/mon-bucket/capture.jpg?sig=abc"
        mock_boto_client = MagicMock(return_value=mock_s3)
        monkeypatch.setattr(twilioMMSAlerte.boto3, "client", mock_boto_client)

        # Tester aussi la conversion RGBA -> RGB
        image_test = Image.new("RGBA", (20, 20), color=(0, 255, 0, 128))
        resultat = alerte_mms.generer_alerte(image_test, "Caméra 2", "Garage")

        assert resultat is True
        assert alerte_mms.payload == {
            "From": "+15550001111",
            "To": "+15550002222",
            "Body": "[Alerte Sécurité] Activité sur Caméra 2 (Garage) le 2026-12-15 à 17:20:00. Capture ci-jointe.",
            "MediaUrl": "https://s3.garage.local/mon-bucket/capture.jpg?sig=abc",
        }

        # Vérifier que l'upload et l'URL présignée ont été appelés avec la bonne clé
        nom_objet_attendu = "alertes/capture_20261215_172000_123456.jpg"
        mock_s3.upload_fileobj.assert_called_once()
        assert mock_s3.upload_fileobj.call_args.kwargs["Bucket"] == "mon-bucket"
        assert mock_s3.upload_fileobj.call_args.kwargs["Key"] == nom_objet_attendu

        mock_s3.generate_presigned_url.assert_called_once_with(
            ClientMethod="get_object",
            Params={"Bucket": "mon-bucket", "Key": nom_objet_attendu},
            ExpiresIn=300,
        )

    def test_generer_alerte_echec_s3_bascule_en_sms(self, alerte_mms, monkeypatch):
        date_fixe = datetime(2026, 12, 15, 17, 20, 0)

        class FauxDatetime:
            @classmethod
            def now(cls):
                return date_fixe

        monkeypatch.setattr(twilioMMSAlerte, "datetime", FauxDatetime)

        # Simuler une panne S3
        mock_s3 = MagicMock()
        mock_s3.upload_fileobj.side_effect = RuntimeError("S3 indisponible")
        monkeypatch.setattr(twilioMMSAlerte.boto3, "client", MagicMock(return_value=mock_s3))

        image_test = Image.new("RGB", (20, 20), color=(0, 0, 255))
        resultat = alerte_mms.generer_alerte(image_test, "Caméra 2", "Garage")

        assert resultat is True
        assert "MediaUrl" not in alerte_mms.payload
        assert "Consultez vos courriels pour la capture." in alerte_mms.payload["Body"]

    def test_envoyer_alerte_succes(self, alerte_sms):
        alerte_sms.session.post.return_value.status_code = 201
        alerte_sms.payload = {"From": "+15550001111", "To": "+15550002222", "Body": "Test"}

        resultat = alerte_sms.envoyer_alerte()

        assert resultat is True
        assert alerte_sms.payload is None
        alerte_sms.session.post.assert_called_once_with(
            "https://api.twilio.com/2010-04-01/Accounts/AC123/Messages.json",
            data={"From": "+15550001111", "To": "+15550002222", "Body": "Test"},
        )

    def test_envoyer_alerte_echec(self, alerte_sms):
        alerte_sms.session.post.return_value.status_code = 400
        alerte_sms.payload = {"From": "+15550001111", "To": "+15550002222", "Body": "Test"}

        resultat = alerte_sms.envoyer_alerte()

        assert resultat is False
        assert alerte_sms.payload == {"From": "+15550001111", "To": "+15550002222", "Body": "Test"}
        alerte_sms.session.post.assert_called_once_with(
            "https://api.twilio.com/2010-04-01/Accounts/AC123/Messages.json",
            data={"From": "+15550001111", "To": "+15550002222", "Body": "Test"},
        )

    def test_envoyer_alerte_sans_payload(self, alerte_sms):
        alerte_sms.payload = None

        resultat = alerte_sms.envoyer_alerte()

        assert resultat is False
        alerte_sms.session.post.assert_not_called()