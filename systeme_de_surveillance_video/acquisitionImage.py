import numpy as np
import numpy.typing as npt
from PIL import Image, UnidentifiedImageError
import io
import requests
from requests.auth import HTTPDigestAuth

class AcquisitionImage:
    base_url : str
    nom_utilisateur : str | None
    mot_de_passe : str | None
    session : requests.Session
    timeout : float

    def __init__(self, base_url : str, nom_utilisateur : str | None, mot_de_passe : str | None, timeout : float = 5) -> None:
        self.base_url = base_url.rstrip("/")
        self.nom_utilisateur = nom_utilisateur
        self.mot_de_passe = mot_de_passe
        self.timeout = timeout

        self.session = requests.Session()
        if nom_utilisateur is not None and mot_de_passe is not None:
            self.session.auth = HTTPDigestAuth(nom_utilisateur, mot_de_passe)


    def connection_camera(self) -> bool:
        """
        Permet de tester la connection a la caméras a l'aide du endpoint status de la caméras
        """

        url_status = f"{self.base_url}/ISAPI/System/status"

        try:
            reponse = self.session.get(url_status, timeout=self.timeout)
            return reponse.status_code == 200
        except requests.RequestException:
            return False
    
    def fetch_image(self) -> bytes | None:
        """
        Permet de cherche un image brute en tableau de byte à l'aide du endpoint picture
        """

        url_image = f"{self.base_url}/ISAPI/Streaming/channels/1/picture"

        try:
            reponse = self.session.get(url_image, timeout=self.timeout)
            if reponse.status_code == 200:
                return reponse.content

            return None
        except requests.RequestException:
            return None
        
        #FAKE_HIKVISION_JPEG = bytes.fromhex(
        #    "FFD8FFE000104A46494600010100000100010000FFDB00430008060607060508"
        #    "0707070909080A0C140D0C0B0B0C1912130F141D1A1F1E1D1A1C1C20242E2720"
        #    "222C231C1C2837292C30313434341F27393D38323C2E333432FFC0000B080001"
        #    "000101011100FFC4001F00000105010101010101000000000000000001020304"
        #    "05060708090A0BFFC400B5100002010303020403050504040000017D01020300"
        #    "041105122131410613516107227114328191A1082342B1C11552D1F024336272"
        #    "82090A161718191A25262728292A3435363738393A434445464748494A535455"
        #    "565758595A636465666768696A737475767778797A838485868788898A929394"
        #    "95969798999AA2A3A4A5A6A7A8A9AAB2B3B4B5B6B7B8B9BAC2C3C4C5C6C7C8C9"
        #    "CAD2D3D4D5D6D7D8D9DAE1E2E3E4E5E6E7E8E9EAF1F2F3F4F5F6F7F8F9FAFFDA"
        #    "0008010100003F007FFFD9"
        #)

        #return FAKE_HIKVISION_JPEG

    def get_image(self) -> np.ndarray[tuple[int, int, int], np.dtype[np.uint8]] | None:
        """Récupère l'image et la convertit en tableau NumPy RGB."""

        image_bytes : bytes | None = self.fetch_image()

        if image_bytes is None:
            return None

        try:
            with Image.open(io.BytesIO(image_bytes)) as img:
                return np.asarray(img.convert("RGB"), dtype=np.uint8)
        except UnidentifiedImageError, OSError :
            return None