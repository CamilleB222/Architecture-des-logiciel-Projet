import twilioMailAlerte
from twilioMailAlerte import TwilioMailAlerte
from serviceAlerte import ServiceAlerte

import pytest
from unittest.mock import MagicMock
from pathlib import Path
from datetime import datetime
from PIL import Image

class TestTwilioMailAlerte:
    
    @pytest.fixture
    def alerte(self):
        """Crée une instance propre de TwilioMailAlerte avec une session mockée."""
        instance = TwilioMailAlerte(
            account_sid="AC123",
            api_key_sid="SK123",
            api_key_secret="secret",
            from_mail="bot@exemple.com",
            from_name="Système Sécurité",
            to_mail="admin@exemple.com",
            to_name="Admin",
        )
        instance.session = MagicMock()
        return instance

    def test_heritage_service_alerte(self, alerte):

        assert isinstance(alerte ,ServiceAlerte) == True

    def test_envoyer_alerte_succes(self, alerte):
        # 1. Créer le mock de la session et de sa réponse
        alerte.session.post.return_value.status_code = 202

        # 2. Préparer un payload
        alerte.payload = {"test": "donnees"}

        # 3. Exécuter et vérifier
        resultat = alerte.envoyer_alerte()

        assert resultat is True
        assert alerte.payload is None
        alerte.session.post.assert_called_once_with(
            "https://comms.twilio.com/v1/Emails",
            json={"test": "donnees"},
        )

    def test_envoyer_alerte_echec(self, alerte):
        # 1. Créer le mock de la session et de sa réponse
        alerte.session.post.return_value.status_code = 501

        # 2. Préparer un payload
        alerte.payload = {"test": "donnees"}

        # 3. Exécuter et vérifier
        resultat = alerte.envoyer_alerte()

        assert resultat is False
        assert alerte.payload == {"test": "donnees"}
        alerte.session.post.assert_called_once_with(
            "https://comms.twilio.com/v1/Emails",
            json={"test": "donnees"},
        )

    def test_generer_alerte_remplit_payload(self ,alerte, monkeypatch):
        # 1. Figer datetime.now() via monkeypatch
        date_fixe = datetime(2026, 12, 15, 17, 20, 0)

        class FauxDatetime:
            @classmethod
            def now(cls):
                return date_fixe

        monkeypatch.setattr(twilioMailAlerte, "datetime", FauxDatetime)

        # 2. Mocker la lecture du fichier HTML (évite de lire le disque)
        monkeypatch.setattr(
            Path,
            "read_text",
            lambda self, encoding="utf-8": "<p>Caméra: $nom_camera | Lieu: $emplacement | Date: $date_heure</p>",
        )

        # 3. Créer une image PIL en mémoire 
        image_test = Image.new("RGBA", (20, 20), color=(255, 0, 0, 128))

        resultat = alerte.generer_alerte(image_test, "Caméra 1", "Entrée Principale")

        assert resultat is True
        assert alerte.payload is not None
        assert alerte.payload["from"] == {"address": "bot@exemple.com", "name": "Système Sécurité"}
        assert alerte.payload["to"] == [{"address": "admin@exemple.com", "name": "Admin"}]
        assert alerte.payload["content"]["subject"] == "Détection de mouvement : Caméra Caméra 1 à 2026-12-15 17:20:00"
        assert alerte.payload["content"]["html"] == "<p>Caméra: Caméra 1 | Lieu: Entrée Principale | Date: 2026-12-15 17:20:00</p>"
        assert alerte.payload["content"]["attachments"][0]["filename"] == "Detection.jpeg"
        assert len(alerte.payload["content"]["attachments"][0]["content"]) > 0