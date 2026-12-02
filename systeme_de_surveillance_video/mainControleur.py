from controleurWindow import ControleurWindow
from acquisitionImage import AcquisitionImage
from threading import Thread, Event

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
        self._s3_key_id = ""
        self._s3_key_secret = ""
        self._s3_end_point = ""
        self._s3_region_name = ""
        
        self.controleur_window.ajouter_observateur(self.evenement_ui)

        self.acquisitionImage = AcquisitionImage(self._url, self._nom_utilisateur, self._mdp)
    
    def evenement_ui(self, evenement:str, payload : object = None):
        if evenement == "demarerSurveillanceTexto":
            self._url, self._nom_utilisateur, self._mdp, self._intervalle,self._sensibilite = self.controleur_window.get_infos_camera()
            self._account_id, self._api_key_id, self._api_key_secret, self._num_exp, self._num_recep, self._s3_key_id, self._s3_key_secret, self._s3_end_point, self._s3_region_name = self.controleur_window.get_infos_alerte_texto()
            
            
        elif evenement == "demarerSurveillanceCourriel":
            self._url, self._nom_utilisateur, self._mdp, self._intervalle,self._sensibilite = self.controleur_window.get_infos_camera()
            self._account_id, self._api_key_id, self._api_key_secret, self._mail_exp, self._mail_recep = self.controleur_window.get_infos_alerte_courriel()

            
        elif evenement == "demarerSurveillanceDeux":
            self._url, self._nom_utilisateur, self._mdp, self._intervalle,self._sensibilite = self.controleur_window.get_infos_camera()
            self._account_id, self._api_key_id, self._api_key_secret, self._mail_exp, self._mail_recep, self._num_exp, self._num_recep, self._s3_key_id, self._s3_key_secret, self._s3_end_point, self._s3_region_name = self.controleur_window.get_infos_alerte_deux()

            
        elif evenement == "arreterSurveillance":
            #arret boucle
            pass
        elif evenement == "testerCamera":
            self._url, self._nom_utilisateur, self._mdp, self._intervalle,self._sensibilite = self.controleur_window.get_infos_camera()
            #controleur_window.resultat_test_camera(#resultat)
            pass
        elif evenement == "testerAlerteTexto":
            #controleur_window.get_infos_test_alerte_texto()
            pass
        elif evenement == "testerAlerteCourriel":
            #controleur_window.get_infos_test_alerte_courriel()
            pass
        elif evenement == "testerAlerteDeux":
            #controleur_window.get_infos_alerte_texto()
            #controleur_window.get_infos_alerte_courriel()
            pass

    def surveillance(self, ):
        while not self._thread_surveillance_event.is_set():


    
       