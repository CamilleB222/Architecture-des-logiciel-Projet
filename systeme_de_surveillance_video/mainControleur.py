from PIL import Image
from pathlib import Path
from PyQt6.QtWidgets import QMessageBox, QApplication
from controleurWindow import ControleurWindow
from acquisitionImage import AcquisitionImage
from signalUI import SignalUI
from twilioMailAlerte import TwilioMailAlerte
from twilioMMSAlerte import TwilioMMSAlerte
from threading import Thread, Event
from detection_personne import analyser_images
import numpy as np
from PyQt6.QtCore import QMetaObject, Qt


class MainControleur:
    _url : str
    _nom_utilisateur : str
    _mdp : str
    _intervalle : int | None
    _sensibilite : str | None

    _account_id : str
    _api_key_id : str
    _api_key_secret : str
    _mail_exp : str
    _mail_recep : str
    _num_exp : str
    _num_recep : str
    _s3_name : str
    _s3_key_id : str
    _s3_key_secret : str
    _s3_end_point : str
    _s3_region_name : str

    _thread_surveillance : Thread | None
    _thread_surveillance_event : Event | None

    _type_alerte : str
    _img1 : np.ndarray | None
    _img2 : np.ndarray | None
    _img_alerte : Image.Image | None

    _relai_ui : SignalUI


    def __init__(self):
        self.controleur_window = ControleurWindow()
        self._relai_ui = SignalUI()
        self._relai_ui.alerte_signal.connect(self.envoyer_alerte)
        
        self._url = ""
        self._nom_utilisateur = ""
        self._mdp = ""
        self._intervalle = None
        self._sensibilite = None
        self._account_id = ""
        self._api_key_id = ""
        self._api_key_secret = ""
        self._mail_exp = ""
        self._mail_recep = ""
        self._num_exp = ""
        self._num_recep = ""
        self._s3_name = ""
        self._s3_key_id = ""
        self._s3_key_secret = ""
        self._s3_end_point = ""
        self._s3_region_name = ""

        self._thread_surveillance = None
        self._thread_surveillance_event = None

        self._type_alerte = ""
        self._img1 = None
        self._img2 = None
        self._img_alerte = None
        
        self.controleur_window.ajouter_observateur(self.evenement_ui)

    #Réaction au notification de controleurWindow
    def evenement_ui(self, evenement:str, payload : object = None):
        if evenement == "demarrerSurveillanceTexto":
            self.get_infos_camera()
            self.get_infos_alerte("Texto")
            self._type_alerte = "Texto"
            self.demarrer_surveillance()            
            
        elif evenement == "demarrerSurveillanceCourriel":
            self.get_infos_camera()
            self.get_infos_alerte("Courriel")
            self._type_alerte = "Courriel"
            self.demarrer_surveillance()

        elif evenement == "demarrerSurveillanceDeux":
            self.get_infos_camera()
            self.get_infos_alerte("Deux")
            self._type_alerte = "Deux"
            self.demarrer_surveillance()
            
        elif evenement == "arreterSurveillance":
            self.arreter_surveillance()
            
        elif evenement == "testerCamera":
            self.get_infos_test_camera()
            acquisitionImageTesteCamera = AcquisitionImage(self._url, self._nom_utilisateur, self._mdp)
            self.controleur_window.resultat_test_camera(acquisitionImageTesteCamera.connection_camera())

        elif evenement == "testerAlerteTexto":
            self.get_infos_test_alerte("Texto")
            self.test_alerte("Texto")
            
        elif evenement == "testerAlerteCourriel":
            self.get_infos_test_alerte("Courriel")
            self.test_alerte("Courriel")
            
        elif evenement == "testerAlerteDeux":
            self.get_infos_test_alerte("Deux")
            self.test_alerte("Deux")

            
    def demarrer_surveillance(self):
        self._thread_surveillance_event = Event()
        self._thread_surveillance = Thread(target=self.surveillance)
        self._thread_surveillance.start()

    def arreter_surveillance(self):
        if self._thread_surveillance_event is not None:
            self._thread_surveillance_event.set()
        if self._thread_surveillance is not None:
            self._thread_surveillance.join()
            self._thread_surveillance = None

        self._thread_surveillance_event = None
        self._img1 = None
        self._img2 = None
        self._img_alerte = None
    
    def surveillance(self):
        acquisitionImage = AcquisitionImage(self._url, self._nom_utilisateur, self._mdp)
        while self._thread_surveillance_event is not None and not self._thread_surveillance_event.is_set():
            if not self._thread_surveillance_event.wait(timeout=self._intervalle):
                image : np.ndarray | None = acquisitionImage.get_image()

                if image is None:
                    continue

                self.controleur_window.rafraichir_image(image)
                #envoie de l'image au système de traitement
                self._img1 = self._img2
                self._img2 = image
                if self._img1 is None or self._sensibilite is None:
                    continue

                resultat = analyser_images(self._img1, self._img2, self._sensibilite)
                pourcentage = resultat["pourcentage_changement"]
                nb_sections = resultat["sections_analysees"]
                nb_total = resultat["sections_totales"]
                nb_personnes = resultat["personnes"]
                self._img_alerte = resultat["image_alerte"]

                if self._img_alerte != None:
                    self._relai_ui.alerte_signal.emit()

    def get_infos_camera(self):
        self._url, self._nom_utilisateur, self._mdp, self._intervalle,self._sensibilite = self.controleur_window.get_infos_camera()
        return
           
    def get_infos_alerte(self, type:str):
        if type == "Texto":
            self._account_id, self._api_key_id, self._api_key_secret, self._num_exp, self._num_recep, self._s3_name, self._s3_key_id, self._s3_key_secret, self._s3_end_point, self._s3_region_name = self.controleur_window.get_infos_alerte_texto()
            return
        elif type == "Courriel":
            self._account_id, self._api_key_id, self._api_key_secret, self._mail_exp, self._mail_recep = self.controleur_window.get_infos_alerte_courriel()
            return
        else:
            self._account_id, self._api_key_id, self._api_key_secret, self._mail_exp, self._mail_recep, self._num_exp, self._num_recep, self._s3_name, self._s3_key_id, self._s3_key_secret, self._s3_end_point, self._s3_region_name = self.controleur_window.get_infos_alerte_deux()
            return
        
    def get_infos_test_camera(self):
        self._url, self._nom_utilisateur, self._mdp, self._intervalle,self._sensibilite = self.controleur_window.get_infos_test_camera()
        return

    def get_infos_test_alerte(self, type:str):
        if type == "Texto":
            self._account_id, self._api_key_id, self._api_key_secret, self._num_exp, self._num_recep, self._s3_name, self._s3_key_id, self._s3_key_secret, self._s3_end_point, self._s3_region_name = self.controleur_window.get_infos_test_alerte_texto()
            return
        elif type == "Courriel":
            self._account_id, self._api_key_id, self._api_key_secret, self._mail_exp, self._mail_recep = self.controleur_window.get_infos_test_alerte_courriel()
            return
        else:
            self._account_id, self._api_key_id, self._api_key_secret, self._mail_exp, self._mail_recep, self._num_exp, self._num_recep, self._s3_name, self._s3_key_id, self._s3_key_secret, self._s3_end_point, self._s3_region_name = self.controleur_window.get_infos_test_alerte_deux()
            return
        
    def test_alerte(self,type:str):
        resultat_test_alerte_texto = False
        resultat_test_alerte_courriel = False

        
        if type == "Texto" or type == "Deux":
            twillio_test_texto_alerte = TwilioMMSAlerte(self._account_id, self._api_key_id, self._api_key_secret, self._num_exp, self._num_recep, self._s3_name, self._s3_key_id, self._s3_key_secret, self._s3_end_point, self._s3_region_name)
            
            chemin_image = Path(__file__).resolve().parent / "test.png"
            if chemin_image.exists():
                img = Image.open(chemin_image)

                if not twillio_test_texto_alerte.generer_alerte(img,"TEST", "TEST"):
                    resultat_test_alerte_texto = False
                    QMessageBox.critical(
                        self.controleur_window.window_parametre,
                        "Erreur",
                        "Impossible de generer une alerte",
                    )
                else:
                    resultat_test_alerte_texto : bool = twillio_test_texto_alerte.envoyer_alerte()
            else:
                resultat_test_alerte_texto : bool = False

            if type == "Texto":
                self.controleur_window.resultat_test_alerte("Texto", resultat_test_alerte_texto)
            
        if type == "Courriel" or type == "Deux":  
            twillio_test_courriel_alerte = TwilioMailAlerte(self._account_id, self._api_key_id, self._api_key_secret, self._mail_exp, "", self._mail_recep, "")    
            
            chemin_image = Path(__file__).resolve().parent / "test.png"
            if chemin_image.exists():
                img = Image.open(chemin_image)

                if not twillio_test_courriel_alerte.generer_alerte(img,"TEST", "TEST"):
                    resultat_test_alerte_courriel = False
                    QMessageBox.critical(
                        self.controleur_window.window_parametre,
                        "Erreur",
                        "Impossible de generer une alerte",
                    )
                else:
                    resultat_test_alerte_courriel : bool = twillio_test_courriel_alerte.envoyer_alerte()
            else:
                resultat_test_alerte_courriel : bool = twillio_test_courriel_alerte.envoyer_alerte()
            
            if type == "Courriel":
                self.controleur_window.resultat_test_alerte("Courriel", resultat_test_alerte_courriel)

        if type == "Deux":
            self.controleur_window.resultat_test_alerte("Deux", resultat_test_alerte_texto, resultat_test_alerte_courriel)

    def envoyer_alerte(self):
        resultat_alerte_courriel = False
        resultat_alerte_texto = False
        
        if self._type_alerte == "Texto" or self._type_alerte == "Deux":
            twillio_texto_alerte = TwilioMMSAlerte(self._account_id, self._api_key_id, self._api_key_secret, self._num_exp, self._num_recep, self._s3_name, self._s3_key_id, self._s3_key_secret, self._s3_end_point, self._s3_region_name)
            
            if self._img_alerte is  None or not twillio_texto_alerte.generer_alerte(self._img_alerte,"Camera", "Laboratoire"):
                QMessageBox.critical(
                    self.controleur_window.window_parametre,
                    "Erreur",
                    "Impossible de generer une alerte",
                )
                resultat_alerte_texto = False
            else:
                resultat_alerte_texto : bool = twillio_texto_alerte.envoyer_alerte()

            if self._type_alerte == "Texto":
                self.controleur_window.resultat_alerte(resultat_alerte_texto, self._img_alerte)

        if self._type_alerte == "Courriel" or self._type_alerte == "Deux":
            twillio_courriel_alerte = TwilioMailAlerte(self._account_id, self._api_key_id, self._api_key_secret, self._mail_exp,"" ,self._mail_recep, "")
            
            if self._img_alerte is  None or not twillio_courriel_alerte.generer_alerte(self._img_alerte,"Camera", "Laboratoire"):
                QMessageBox.critical(
                    self.controleur_window.window_parametre,
                    "Erreur",
                    "Impossible de generer une alerte",
                )
                resultat_alerte_courriel = False
            else:
                resultat_alerte_courriel : bool = twillio_courriel_alerte.envoyer_alerte()

            if self._type_alerte == "Courriel":
                self.controleur_window.resultat_alerte(resultat_alerte_courriel, self._img_alerte)

        if self._type_alerte == "Deux":
            self.controleur_window.resultat_alerte(resultat_alerte_courriel and resultat_alerte_texto, self._img_alerte)