import numpy as np
import cupy as cp

class DetectionDeChangement:

    def __init__(self, seuil_rgb : int = 25): 
        self.seuil_rgb = seuil_rgb

    def comparer_images(self,image1 : np.ndarray,image2 : np.ndarray):

        if image1.shape != image2.shape:
            raise ValueError("Les images n'ont pas la même résolution")

        #convertir sur 16 bit pour pas depasser
        image1 = cp.asarray(image1, dtype=cp.int16)
        image2 = cp.asarray(image2, dtype=cp.int16)

        #comparer chaque pixels des 2 images
        difference_RGB = cp.abs(image2 - image1)

        #calculer la moyenne des différences RGB (axis0 = hauteur, axis1 = largeur, axis2 = RGB)
        difference_RGB_moyenne = cp.mean(difference_RGB, axis = 2)

        #determiner les pixels modifiés en fonction du seuil
        pixel_modifier = difference_RGB_moyenne > self.seuil_rgb
        
        #Eliminer les pixels du changement d'heure
        pixel_modifier[89:137, 83:831] = False

        #Exclure la zone du changement d'heure
        nombre_pixels_total = pixel_modifier.size - (48 * 748)  

        #Calculer le nombre de pixels modifiés et le pourcentage de changement
        nombre_pixels_modifies = cp.count_nonzero(pixel_modifier)
        pourcentage = (nombre_pixels_modifies/nombre_pixels_total) * 100

        print("Type de la matrice :", type(difference_RGB))
        print("GPU utilisé :", difference_RGB.device)

        pixel_modifier = cp.asnumpy(pixel_modifier)
        pourcentage = float(pourcentage.item())
        return pixel_modifier, pourcentage

