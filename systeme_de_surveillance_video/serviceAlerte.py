from abc import ABC, abstractmethod
from PIL.Image import Image

class ServiceAlerte(ABC):

    @abstractmethod
    def generer_alerte(self, image : Image, nom_camera : str, emplacement : str) -> bool:
        pass

    @abstractmethod
    def envoyer_alerte(self) -> bool:
        pass