import numpy as np

class DetectionDeChangement:

    def __init__(self, seuil_rgb : int = 25): 
        self.seuil_rgb = seuil_rgb

    def comparer_images(self,image1 : np.ndarray,image2 : np.ndarray):

        if image1.shape != image2.shape:
            raise ValueError("Les images n'ont pas la même résolution")

        #convertir sur 16 bit pour pas depasser
        image1 = image1.astype(np.int16)
        image2 = image2.astype(np.int16)

        #comparer chaque pixels des 2 images
        difference_RGB = np.abs(image2 - image1)

        #calculer la moyenne des différences RGB (axis0 = hauteur, axis1 = largeur, axis2 = RGB)
        difference_RGB_moyenne = np.mean(difference_RGB, axis = 2)

        pixel_modifier = difference_RGB_moyenne > self.seuil_rgb
        nombre_pixels_total = pixel_modifier.size
        nombre_pixels_modifies = np.count_nonzero(pixel_modifier)
        pourcentage = (nombre_pixels_modifies/nombre_pixels_total) * 100
        
        return pixel_modifier, pourcentage

