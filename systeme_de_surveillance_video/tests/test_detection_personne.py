from detection_personne import analyser_images
from PIL import Image
import pytest
from pathlib import Path
import numpy as np
from io import BytesIO

class TestDetectionPersonne:

    @pytest.fixture
    def base_path(self):
        return  Path(__file__).resolve().parent.parent

    def test_personne_detectee_sur_image_valide(self, base_path):
        
        fake_image1 = Image.open(base_path / "testCamera1.jpg")
        fake_image2 = Image.open(base_path / "testCamera2.jpg")

        dict_diff = analyser_images(np.array(fake_image1), np.array(fake_image2), "")

        assert dict_diff["pourcentage_changement"] > 1
        assert sum(bool(x) for x in dict_diff["personnes"]) > 1

    def test_aucune_personne_sur_image_vide(self, base_path):
        fake_image1 = Image.open(base_path / "testCamera3.jpg")
        fake_image2 = Image.open(base_path / "testCamera4.jpg")

        dict_diff = analyser_images(np.array(fake_image1), np.array(fake_image2), "")

        assert dict_diff["pourcentage_changement"] == pytest.approx(0.00, abs=0.01)
        assert sum(bool(x) for x in dict_diff["personnes"]) == 0

    def test_gestion_image_none_ou_invalide(self, base_path):
        fake_image1 = None
        fake_image2 = Image.open(base_path / "testCamera4.jpg")

        with pytest.raises(ValueError):
            _ = analyser_images(np.array(fake_image1), np.array(fake_image2), "")

    def creer_image_pillow_corrompue(self) -> Image.Image:
        bruit = np.random.randint(0, 256, (200, 200, 3), dtype=np.uint8)
        tampon_valide = BytesIO()
        Image.fromarray(bruit).save(tampon_valide, format="JPEG")
        octets = tampon_valide.getvalue()

        tampon_corrompu = BytesIO(octets[:-50])
        tampon_corrompu.seek(0)

        return Image.open(tampon_corrompu)

    def test_analyser_images_avec_image_corrompue(self):
        fake_image1 = Image.new("RGB", (100, 100), color="white")
        fake_image2 = self.creer_image_pillow_corrompue()

        with pytest.raises(OSError):
            analyser_images(np.array(fake_image1), np.array(fake_image2), "")