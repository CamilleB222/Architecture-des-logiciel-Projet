from tkinter import Image
from PyQt6.QtWidgets import QMessageBox
from controleurWindow import ControleurWindow
from acquisitionImage import AcquisitionImage
from twilioMailAlerte import TwilioMailAlerte
from twilioMMSAlerte import TwilioMMSAlerte
from threading import Thread, Event
import numpy as np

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

    _thread_surveillance : Thread
    _thread_surveillance_event : Event


    def __init__(self):
        self.controleur_window = ControleurWindow()
        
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
        
        self.controleur_window.ajouter_observateur(self.evenement_ui)

    
    def evenement_ui(self, evenement:str, payload : object = None):
        if evenement == "demarerSurveillanceTexto":
            self._url, self._nom_utilisateur, self._mdp, self._intervalle,self._sensibilite = self.controleur_window.get_infos_camera()
            self._account_id, self._api_key_id, self._api_key_secret, self._num_exp, self._num_recep, self._s3_name, self._s3_key_id, self._s3_key_secret, self._s3_end_point, self._s3_region_name = self.controleur_window.get_infos_alerte_texto()
            self.demarer_surveillance()            
            
        elif evenement == "demarerSurveillanceCourriel":
            self._url, self._nom_utilisateur, self._mdp, self._intervalle,self._sensibilite = self.controleur_window.get_infos_camera()
            self._account_id, self._api_key_id, self._api_key_secret, self._mail_exp, self._mail_recep = self.controleur_window.get_infos_alerte_courriel()
            self.demarer_surveillance()

            
        elif evenement == "demarerSurveillanceDeux":
            self._url, self._nom_utilisateur, self._mdp, self._intervalle,self._sensibilite = self.controleur_window.get_infos_camera()
            self._account_id, self._api_key_id, self._api_key_secret, self._mail_exp, self._mail_recep, self._num_exp, self._num_recep, self._s3_name, self._s3_key_id, self._s3_key_secret, self._s3_end_point, self._s3_region_name = self.controleur_window.get_infos_alerte_deux()
            
            self.demarer_surveillance()
            
        elif evenement == "arreterSurveillance":
            self.arreter_surveillance()
            #arret boucle
            pass
        elif evenement == "testerCamera":
            self._url, self._nom_utilisateur, self._mdp, self._intervalle,self._sensibilite = self.controleur_window.get_infos_test_camera()
            acquisitionImageTesteCamera = AcquisitionImage(self._url, self._nom_utilisateur, self._mdp)
            self.controleur_window.resultat_test_camera(acquisitionImageTesteCamera.connection_camera())

        elif evenement == "testerAlerteTexto":
            self._account_id, self._api_key_id, self._api_key_secret, self._num_exp, self._num_recep, self._s3_name, self._s3_key_id, self._s3_key_secret, self._s3_end_point, self._s3_region_name = self.controleur_window.get_infos_test_alerte_texto()
            twillio_test_texto_alerte = TwilioMMSAlerte(self._account_id, self._api_key_id, self._api_key_secret, self._num_exp, self._num_recep, self._s3_name, self._s3_key_id, self._s3_key_secret, self._s3_end_point, self._s3_region_name)
            img = Image.open("test.png")
            if not twillio_test_texto_alerte.generer_alerte(img,"TEST", "TEST"):
                QMessageBox.critical(
                    self.controleur_window.window_parametre,
                    "Erreur",
                    "Impossible de generer une alerte",
                )
            else:
                resultat_test_alerte_texto : bool = twillio_test_texto_alerte.envoyer_alerte()
            
            self.controleur_window.resultat_test_alerte("Texto", resultat_test_alerte_texto)

        elif evenement == "testerAlerteCourriel":
            self._account_id, self._api_key_id, self._api_key_secret, self._mail_exp, self._mail_recep = self.controleur_window.get_infos_test_alerte_courriel()
            twillio_test_texto_alerte = TwilioMailAlerte(self._account_id, self._api_key_id, self._api_key_secret, self._mail_exp, "", self._mail_recep, "")    
            img = Image.open("test.png")
            if not twillio_test_texto_alerte.generer_alerte(img,"TEST", "TEST"):
                QMessageBox.critical(
                    self.controleur_window.window_parametre,
                    "Erreur",
                    "Impossible de generer une alerte",
                )
            else:
                resultat_test_alerte_texto : bool = twillio_test_texto_alerte.envoyer_alerte()
            
            self.controleur_window.resultat_test_alerte("Courriel", resultat_test_alerte_texto)

        elif evenement == "testerAlerteDeux":
            self._account_id, self._api_key_id, self._api_key_secret, self._num_exp, self._num_recep, self._s3_name, self._s3_key_id, self._s3_key_secret, self._s3_end_point, self._s3_region_name = self.controleur_window.get_infos_test_alerte_texto()
            twillio_test_texto_alerte = TwilioMMSAlerte(self._account_id, self._api_key_id, self._api_key_secret, self._num_exp, self._num_recep, self._s3_name, self._s3_key_id, self._s3_key_secret, self._s3_end_point, self._s3_region_name)
            img = Image.open("test.png")
            if not twillio_test_texto_alerte.generer_alerte(img,"TEST", "TEST"):
                QMessageBox.critical(
                    self.controleur_window.window_parametre,
                    "Erreur",
                    "Impossible de generer une alerte",
                )
            else:
                resultat_test_alerte_texto : bool = twillio_test_texto_alerte.envoyer_alerte()
            
            self.controleur_window.resultat_test_alerte("Texto", resultat_test_alerte_texto)
            #controleur_window.get_infos_alerte_texto()
            #controleur_window.get_infos_alerte_courriel()
            pass

    def demarer_surveillance(self):
        self._thread_surveillance_event = Event()
        self._thread_surveillance = Thread(target=self.surveillance)
        self._thread_surveillance.start()

    def arreter_surveillance(self):
        self._thread_surveillance_event.set()
        if self._thread_surveillance is not None:
            self._thread_surveillance.join()
            self._thread_surveillance = None

        self._thread_surveillance_event = None
    
    def surveillance(self):
        while not self._thread_surveillance_event.is_set():
            if not self._thread_surveillance_event.wait(timeout=self._intervalle):
                image : np.ndarray = self.acquisitionImage.get_image()
                self.controleur_window.rgb_to_pixmap(image)
                #Ajouter l'envoie de l'image aux système de traitement

            self._account_id, self._api_key_id, self._api_key_secret, self._mail_exp, self._mail_recep = self.controleur_window.get_infos_test_alerte_courriel()
            twillio_test_texto_alerte = TwilioMailAlerte(self._account_id, self._api_key_id, self._api_key_secret, self._mail_exp, "", self._mail_recep, "")    
            img = Image.open("test.png")
            if not twillio_test_texto_alerte.generer_alerte(img,"TEST", "TEST"):
                QMessageBox.critical(
                    self.controleur_window.window_parametre,
                    "Erreur",
                    "Impossible de generer une alerte",
                )
            else:
                resultat_test_alerte_texto : bool = twillio_test_texto_alerte.envoyer_alerte()
            
            self.controleur_window.resultat_test_alerte("Courriel", resultat_test_alerte_texto)            

    
       