from detection_changement import DetectionDeChangement
import numpy as np
import pytest


class TestDetectionChangement:
    def test_aucun_changement_images_identiques(self):


        detection = DetectionDeChangement()
        fake_image1 = np.zeros((480, 640, 3), dtype=np.uint8)
        fake_image2 = np.zeros((480, 640, 3), dtype=np.uint8)


        pixel_modifier, pourcentage = detection.comparer_images(fake_image1, fake_image2)

        assert np.count_nonzero(pixel_modifier) == 0
        assert pourcentage == pytest.approx(0.00, abs=0.01)

    def test_changement_detecte_images_differentes(self):
        detection = DetectionDeChangement()
        fake_image1 = np.random.randint(0, 256, size=(480, 640, 3), dtype=np.uint8)
        fake_image2 = np.random.randint(0, 256, size=(480, 640, 3), dtype=np.uint8)

        pixel_modifier, pourcentage = detection.comparer_images(fake_image1, fake_image2)

        assert np.count_nonzero(pixel_modifier) != 0
        assert pourcentage > 10.00


    def test_gestion_dimensions_differentes_ou_none(self):

        detection = DetectionDeChangement()

        fake_image1 = np.zeros((480, 640, 3), dtype=np.uint8)
        fake_image2 = np.zeros((800, 640, 3), dtype=np.uint8)

        with pytest.raises(ValueError):
            _, _ = detection.comparer_images(fake_image1, fake_image2)