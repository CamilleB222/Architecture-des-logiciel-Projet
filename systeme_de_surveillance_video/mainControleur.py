from controleurWindow import ControleurWindow

class MainControleur:
    def __init__(self):
        self.controleur_window = ControleurWindow()
         
        self.controleur_window.ajouter_observateur(self.evenement_ui)
    
    def evenement_ui(self, evenement:str, payload : object = None):
        if evenement == "demarerSurveillanceTexto":
            #boucle de get_image 
                #controleur_window.get_infos_camera()
                #controleur_window.get_infos_alerte_texto()
                #controleur_window.rafraichir_image(#n.parray)
            pass
        elif evenement == "demarerSurveillanceCourriel":
            #boucle de get_image 
                #controleur_window.get_infos_camera()
                #controleur_window.get_infos_alerte_courriel()
                #controleur_window.rafraichir_image(#n.parray)
            pass
        elif evenement == "demarerSurveillanceDeux":
            #boucle de get_image 
                #controleur_window.get_infos_camera()
                #controleur_window.get_infos_alerte_deux()
                #controleur_window.rafraichir_image(#n.parray)
            pass
        elif evenement == "arreterSurveillance":
            #arret boucle
            pass
        elif evenement == "testerCamera":
            #controleur_window.get_infos_test_camera()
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

    
       