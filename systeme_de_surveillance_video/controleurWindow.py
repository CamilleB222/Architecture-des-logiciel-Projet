import numpy as np
from PyQt6.QtWidgets import QDialog, QLabel, QMessageBox, QVBoxLayout, QWidget
from PyQt6.QtCore import QTimer, Qt
from PyQt6.QtGui import QImage,QPixmap
from typing import Callable
from PIL import Image

from windowPrincipale import WindowPrincipale
from windowParametre import WindowParametre

Observateur = Callable[[str,object], None]

class ControleurWindow:
    window_principal : WindowPrincipale
    window_parametre : WindowParametre
    _observateurs : list[Observateur]
    _surveillance_camera : bool
    _camera_valide : bool
    _alerte_valide : bool

    _tester_camera : bool
    _url : str
    _nom_utilisateur : str
    _mdp : str
    _intervalle : int | None
    _sensibilite : str | None

    _tester_alerte_texto : bool
    _tester_alerte_courriel : bool
    _type_alerte : str | None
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

    def __init__(self):
        self.window_principal = WindowPrincipale()

        self._observateurs = []
        self._surveillance_camera = False
        self._camera_valide = False
        self._alerte_valide = False
        self._tester_camera = False
        self._url = ""
        self._nom_utilisateur = ""
        self._mdp = ""
        self._intervalle = None
        self._sensibilite = None
        self._tester_alerte_texto = False
        self._tester_alerte_courriel = False
        self._type_alerte = None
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
        
        self.window_principal.show()
        self.window_principal.bouton_demarrer.setStyleSheet(STYLE_VERT)

        self.window_principal.bouton_demarrer.clicked.connect(self.gerer_bouton_demarrer)
        self.window_principal.bouton_parametre.clicked.connect(self.gerer_bouton_parametre)

    #Gestion observateur
    def ajouter_observateur(self, observateur : Observateur) -> None:
        if observateur not in self._observateurs:
            self._observateurs.append(observateur)

    def retirer_observateur(self, observateur : Observateur) -> None:
        if observateur in self._observateurs:
            self._observateurs.remove(observateur)

    def notifier(self, evenement: str, payload: object = None) -> None:
        for obs in list(self._observateurs):
            obs(evenement, payload)

    def gerer_bouton_demarrer(self):
        #Si pas de surveillance en cours
        if self._surveillance_camera is False:
            """#Si pas de caméra connecté ni d'alerte configuré (fonctionnelle)
            if self._camera_valide is False and self._alerte_valide is False:
                QMessageBox.warning(self.window_principal, "Caméra et alerte non configurée", "Veuillez entrer les informations de la caméra et les alertes dans les paramètres et tester.")
                return
            elif self._camera_valide is False:
                QMessageBox.warning(self.window_principal, "Caméra non configurée", "Veuillez entrer les informations de la caméra dans les paramètres et tester.")
                return
            elif self._alerte_valide is False:
                QMessageBox.warning(self.window_principal, "Alerte non configurée", "Veuillez entrer les informations pour les alertes dans les paramètres et tester.")
                return
            #Si caméra connecté (fonctionnelle)
            else:
                self.window_principal.bouton_demarrer.setText("Arrêter la surveillance")
                self.window_principal.bouton_demarrer.setStyleSheet(STYLE_ROUGE)
                self._surveillance_camera = True
                if self._type_alerte == "Texto":
                    self.notifier("demarrerSurveillanceTexto")
                    return
                elif self._type_alerte == "Courriel":
                    self.notifier("demarrerSurveillanceCourriel")
                    return
                else:
                    self.notifier("demarrerSurveillanceDeux")
                    return"""

            #test
            
            self.window_principal.bouton_demarrer.setText("Arrêter la surveillance")
            self.window_principal.bouton_demarrer.setStyleSheet(STYLE_ROUGE)
            self._surveillance_camera = True
            img_rgb = np.zeros((3, 3, 3), dtype=np.uint8)
            img_rgb[1, 1] = [255, 255, 255]
            self.rafraichir_image(img_rgb)
            
            
        #Si surveillance en cours
        else:
            self.window_principal.bouton_demarrer.setText("Démarrer la surveillance")
            self.window_principal.bouton_demarrer.setStyleSheet(STYLE_VERT)
            self.window_principal.label_image.clear()
            self.window_principal.label_image.setText("Attente d'une image...")
            self._surveillance_camera = False
            self.notifier("arreterSurveillance")
            return
        
    def rafraichir_image(self, frame : np.ndarray):
            image = self.window_principal.label_image
            if frame is None:
                image.clear()
                image.setText("Aucune image disponible")
                return
            pixmap = self.rgb_to_pixmap(frame)
            scaled = pixmap.scaled(
                700,
                395,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            image.setPixmap(scaled)

    def rgb_to_pixmap(self, frame_rgb : np.ndarray) -> QPixmap:
        arr = np.ascontiguousarray(frame_rgb, dtype=np.uint8)
        h, w, _ = arr.shape
        bytes_per_line = 3 * w
        qimg = QImage(arr.data, w, h, bytes_per_line, QImage.Format.Format_RGB888)
        return QPixmap.fromImage(qimg.copy())

    def resultat_alerte (self, resultat : bool, img : Image.Image | None = None):
        if not resultat:
            return
        
        img_affichable = self.pil_to_pixmap(img)

        fenetre_alerte = QDialog(self.window_principal)
        fenetre_alerte.setWindowTitle("Changement détecté")
        layout = QVBoxLayout(fenetre_alerte)

        if self._type_alerte == "Texto":
            description = "Un changement à été détecté par la caméra, vous aller recevoir une alerte par texto"
        elif self._type_alerte == "Courriel":
            description = "Un changement à été détecté par la caméra, vous aller recevoir une alerte par courriel"
        else:
            description = "Un changement à été détecté par la caméra, vous aller recevoir une alerte par texto et par courriel"
        infos = QLabel(description)
        
        image = QLabel()
        image.setAlignment(Qt.AlignmentFlag.AlignCenter)

        if img is not None:
            img_affichable = self.pil_to_pixmap(img)
            image.setPixmap(
                img_affichable.scaled(
                    800,
                    600,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
            )
        else: 
            image.setText("Aucune image d'alerte disponible")
            
        layout.addWidget(infos, Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(image)
        fenetre_alerte.resize(820,620)
        fenetre_alerte.show()
        QTimer.singleShot(2000, fenetre_alerte.close)


    def pil_to_pixmap(self, img : Image.Image):
        rgb = img.convert("RGB")
        w, h = rgb.size
        data = rgb.tobytes("raw", "RGB")
        bytes_par_ligne = 3 * w
        qimg = QImage(data, w, h, bytes_par_ligne, QImage.Format.Format_RGB888)
        return QPixmap.fromImage(qimg.copy())
    
    def gerer_bouton_parametre(self):
        self.window_parametre = WindowParametre()

        self.windowParametre()
        self.window_parametre.show()

    def windowParametre(self):
        #entré les anciennes valeurs
        self.window_parametre.txt_URL.setText(self._url)
        self.window_parametre.txt_nom_utilisateur.setText(self._nom_utilisateur)
        self.window_parametre.txt_mdp.setText(self._mdp)
        if self._intervalle == 0.5:
            self.window_parametre.interval.setCurrentIndex(1)
        elif self._intervalle == 1:
            self.window_parametre.interval.setCurrentIndex(2)
        elif self._intervalle == 2:
            self.window_parametre.interval.setCurrentIndex(3)
        elif self._intervalle == 3:
            self.window_parametre.interval.setCurrentIndex(4)
        elif self._intervalle == 4:
            self.window_parametre.interval.setCurrentIndex(5)
        elif self._intervalle == 5:
            self.window_parametre.interval.setCurrentIndex(6)
        else:
            self.window_parametre.interval.setCurrentIndex(0)
        if self._sensibilite == "Faible":
            self.window_parametre.sensibilite.setCurrentIndex(1)
        elif self._sensibilite == "Moyenne":
            self.window_parametre.sensibilite.setCurrentIndex(2)
        elif self._sensibilite == "Élevée":
            self.window_parametre.sensibilite.setCurrentIndex(3)
        else:
            self.window_parametre.sensibilite.setCurrentIndex(0)
        if self._type_alerte == "Texto":
            self.window_parametre.type.setCurrentIndex(1)
        elif self._type_alerte == "Courriel":
            self.window_parametre.type.setCurrentIndex(2)
        elif self._type_alerte == "Les deux":
            self.window_parametre.type.setCurrentIndex(3)
        else:
            self.window_parametre.type.setCurrentIndex(0)
        self.window_parametre.txt_account_id.setText(self._account_id)
        self.window_parametre.txt_api_key_id.setText(self._api_key_id)
        self.window_parametre.txt_api_key_secret.setText(self._api_key_secret)
        self.window_parametre.txt_mail_expédition.setText(self._mail_exp)
        self.window_parametre.txt_mail_reception.setText(self._mail_recep)
        self.window_parametre.txt_num_expédition.setText(self._num_exp)
        self.window_parametre.txt_num_reception.setText(self._num_recep)
        self.window_parametre.txt_S3_name.setText(self._s3_name)
        self.window_parametre.txt_S3_key_id.setText(self._s3_key_id)
        self.window_parametre.txt_S3_key_secret.setText(self._s3_key_secret)
        self.window_parametre.txt_S3_end_point.setText(self._s3_end_point)
        self.window_parametre.txt_S3_region_name.setText(self._s3_region_name)

        #On ne peut pas modifier les parametres si la surveillance est en cours
        if self._surveillance_camera:
            self.window_parametre.bouton_enregistrer.setEnabled(False)
            QMessageBox.information(self.window_parametre, "Enregistrement", "Pour pouvoir modifier les paramètes, veuillez arrêter la surveillance.")
        else:
            self.window_parametre.bouton_enregistrer.setEnabled(True)

        self.window_parametre.type.currentTextChanged.connect(self.changement_type_alerte)
        self.changement_type_alerte(self._type_alerte)

        self.window_parametre.bouton_test_camera.clicked.connect(self.gerer_bouton_tester_camera)

        self.window_parametre.action_texto.triggered.connect(lambda:self.gerer_bouton_tester_alerte("Texto"))
        self.window_parametre.action_courriel.triggered.connect(lambda:self.gerer_bouton_tester_alerte("Courriel"))
        self.window_parametre.action_deux.triggered.connect(lambda:self.gerer_bouton_tester_alerte("Deux"))

        infos_cam = [
            self.window_parametre.txt_URL,
            self.window_parametre.txt_nom_utilisateur,
            self.window_parametre.txt_mdp,
        ]
        for info in infos_cam:
            info.textChanged.connect(self.changement_info_cam)

        infos_alerte_texto = [
            self.window_parametre.txt_account_id,
            self.window_parametre.txt_api_key_id,
            self.window_parametre.txt_api_key_secret,
            self.window_parametre.txt_num_expédition,
            self.window_parametre.txt_num_reception,
            self.window_parametre.txt_S3_name,
            self.window_parametre.txt_S3_key_id,
            self.window_parametre.txt_S3_key_secret,
            self.window_parametre.txt_S3_end_point,
            self.window_parametre.txt_S3_region_name,
        ]
        for info in infos_alerte_texto:
            info.textChanged.connect(self.changement_info_alerte_texto)

        infos_alerte_courriel = [
            self.window_parametre.txt_account_id,
            self.window_parametre.txt_api_key_id,
            self.window_parametre.txt_api_key_secret,
            self.window_parametre.txt_mail_expédition,
            self.window_parametre.txt_mail_reception,
        ]
        for info in infos_alerte_courriel:
            info.textChanged.connect(self.changement_info_alerte_courriel)

        self.window_parametre.bouton_annuler.clicked.connect(self.gerer_bouton_annuler)
        self.window_parametre.bouton_enregistrer.clicked.connect(self.gerer_bouton_enregistrer)

    #Pour changer l'affichage selon le type d'alerte demandé
    def changement_type_alerte(self, type : str):
        afficher_commun = type in ("Texto", "Courriel", "Les deux")
        afficher_texto = type in ("Texto", "Les deux")
        afficher_courriel = type in ("Courriel", "Les deux")

        self.afficher_infos(self.window_parametre.infos_alerte_communs, afficher_commun)
        self.afficher_infos(self.window_parametre.infos_alerte_texto, afficher_texto)
        self.afficher_infos(self.window_parametre.infos_alerte_mail, afficher_courriel)

        self.centrer_fenetre_parametre()

    def afficher_infos(self, infos : list[QWidget], visible : bool):
        for info in infos:
            info.setVisible(visible)
    
    def changement_info_cam(self):
        self._tester_camera = False

    def changement_info_alerte_texto(self):
        self._tester_alerte_texto = False

    def changement_info_alerte_courriel(self):
        self._tester_alerte_courriel = False
    
    def gerer_bouton_tester_camera(self):
        #On peut seulement tester si tous les champs sont remplis
        if self.window_parametre.txt_URL.text().strip() == "" or self.window_parametre.txt_nom_utilisateur.text().strip() == "" or self.window_parametre.txt_mdp.text().strip() == "" or self.window_parametre.sensibilite.currentText() == "Choix":
            QMessageBox.warning(self.window_parametre, "Teste caméra", "Veuillez remplir tous les champs de la section 'Caméra'.")
            return
        else:
            self.notifier("testerCamera")
            return

    #Envoyer infos entré dans les champs 
    def get_infos_test_camera(self):
        url = self.window_parametre.txt_URL.text()
        nom_utilisateur = self.window_parametre.txt_nom_utilisateur.text()
        mdp = self.window_parametre.txt_mdp.text()
        intervalle = self.window_parametre.interval.currentText()
        sensibilite = self.window_parametre.sensibilite.currentText()
        return url, nom_utilisateur, mdp, intervalle, sensibilite

    def resultat_test_camera(self, result : bool):
        if result:
            QMessageBox.warning(self.window_parametre, "Caméra configurée", "Accès à la caméra réussi.")
            self._tester_camera = True
            return
        else:
            QMessageBox.warning(self.window_parametre, "Caméra non configurée", "Accès à la caméra échoué.")
            self._tester_camera = False
            return            

    def gerer_bouton_tester_alerte(self, type:str):
        #On peut seulement tester si tous les champs sont remplis
        if self.window_parametre.txt_account_id.text().strip() == "" or self.window_parametre.txt_api_key_id.text().strip() == "" or self.window_parametre.txt_api_key_secret.text().strip() == "" or self.window_parametre.type.currentText() == "Choix":
            QMessageBox.warning(self.window_parametre, "Teste alerte", "Veuillez remplir tous les champs de la section 'Service d'alerte'.")
            return
        else:
            if type == "Texto":
                if self.window_parametre.txt_num_expédition.text().strip() == "" or self.window_parametre.txt_num_reception.text().strip() == "" or self.window_parametre.txt_S3_key_id.text().strip() == "" or self.window_parametre.txt_S3_key_secret.text().strip() == "" or self.window_parametre.txt_S3_end_point.text().strip() == "" or self.window_parametre.txt_S3_region_name.text().strip() == "":
                    QMessageBox.warning(self.window_parametre, "Teste alerte", "Veuillez remplir tous les champs de la section 'Service d'alerte'.")
                    return
                else:
                    self.notifier("testerAlerteTexto")
                    return
            elif type == "Courriel":
                if self.window_parametre.txt_mail_expédition.text().strip() == "" or self.window_parametre.txt_mail_reception.text().strip() == "":
                    QMessageBox.warning(self.window_parametre, "Teste alerte", "Veuillez remplir tous les champs de la section 'Service d'alerte'.")
                    return
                else:
                    self.notifier("testerAlerteCourriel")
                    return
            elif type == "Deux":
                if self.window_parametre.txt_num_expédition.text().strip() == "" or self.window_parametre.txt_num_reception.text().strip() == "" or self.window_parametre.txt_S3_key_id.text().strip() == "" or self.window_parametre.txt_S3_key_secret.text().strip() == "" or self.window_parametre.txt_S3_end_point.text().strip() == "" or self.window_parametre.txt_S3_region_name.text().strip() == "" or self.window_parametre.txt_mail_expédition.text().strip() == "" or self.window_parametre.txt_mail_reception.text().strip() == "":
                    QMessageBox.warning(self.window_parametre, "Teste alerte", "Veuillez remplir tous les champs de la section 'Service d'alerte'.")
                    return                 
                else:
                    self.notifier("testerAlerteDeux")
                    return

    #Envoyer infos entré dans les champs
    def get_infos_test_alerte_texto(self):
        account_id = self.window_parametre.txt_account_id.text()
        api_key_id = self.window_parametre.txt_api_key_id.text()
        api_key_secret = self.window_parametre.txt_api_key_secret.text()
        num_exp = self.window_parametre.txt_num_expédition.text()
        num_recep = self.window_parametre.txt_num_reception.text()
        s3_name = self.window_parametre.txt_s3_name.text()
        s3_key_id = self.window_parametre.txt_S3_key_id.text()
        s3_key_secret = self.window_parametre.txt_S3_key_secret.text()
        s3_end_point = self.window_parametre.txt_S3_end_point.text()
        s3_region_name = self.window_parametre.txt_S3_region_name.text()
        return account_id, api_key_id, api_key_secret, num_exp, num_recep, s3_name, s3_key_id, s3_key_secret, s3_end_point, s3_region_name
    def get_infos_test_alerte_courriel(self):
        account_id = self.window_parametre.txt_account_id.text()
        api_key_id = self.window_parametre.txt_api_key_id.text()
        api_key_secret = self.window_parametre.txt_api_key_secret.text()
        mail_exp = self.window_parametre.txt_mail_expédition.text()
        mail_recep = self.window_parametre.txt_mail_reception.text()
        return account_id, api_key_id, api_key_secret, mail_exp, mail_recep
    def get_infos_test_alerte_deux(self):
        account_id = self.window_parametre.txt_account_id.text()
        api_key_id = self.window_parametre.txt_api_key_id.text()
        api_key_secret = self.window_parametre.txt_api_key_secret.text()
        mail_exp = self.window_parametre.txt_mail_expédition.text()
        mail_recep = self.window_parametre.txt_mail_reception.text()
        num_exp = self.window_parametre.txt_num_expédition.text()
        num_recep = self.window_parametre.txt_num_reception.text()
        s3_name = self.window_parametre.txt_S3_name.text()
        s3_key_id = self.window_parametre.txt_S3_key_id.text()
        s3_key_secret = self.window_parametre.txt_S3_key_secret.text()
        s3_end_point = self.window_parametre.txt_S3_end_point.text()
        s3_region_name = self.window_parametre.txt_S3_region_name.text()
        return account_id, api_key_id, api_key_secret, mail_exp, mail_recep, num_exp, num_recep, s3_name, s3_key_id, s3_key_secret, s3_end_point, s3_region_name

    def resultat_test_alerte(self, type:str, result1:bool, result2: bool | None = None):
        if type == "Texto":
            if result1:
                QMessageBox.warning(self.window_parametre, "Teste alerte par texto", "Teste de la notification par texto réussi.")
                self._tester_alerte_texto = True
                return
            else:
                QMessageBox.warning(self.window_parametre, "Teste alerte par texto", "Teste de la notification par texto échoué.")
                self._tester_alerte_texto = False
                return 
        elif type == "Courriel":
            if result1:
                QMessageBox.warning(self.window_parametre, "Teste alerte par courriel", "Teste de la notification par courriel réussi.")
                self._tester_alerte_courriel = True
                return
            else:
                QMessageBox.warning(self.window_parametre, "Teste alerte par courriel", "Teste de la notification par courriel échoué.")
                self._tester_alerte_courriel = False
                return
        elif type == "Deux":
            if result1 and result2:
                QMessageBox.warning(self.window_parametre, "Teste alerte par texto", "Teste de la notification par texto réussi.")
                self._tester_alerte_texto = True
                self._tester_alerte_courriel = True
                return
            elif result1:
                QMessageBox.warning(self.window_parametre, "Teste alerte par texto", "Teste de la notification par texto réussi.")
                self._tester_alerte_texto = True
                return
            elif result2:
                QMessageBox.warning(self.window_parametre, "Teste alerte par courriel", "Teste de la notification par courriel réussi.")
                self._tester_alerte_courriel = True
                return                             
            else:
                QMessageBox.warning(self.window_parametre, "Teste alerte par texto", "Teste de la notification par texto échoué.")
                self._tester_alerte_texto = False
                self._tester_alerte_courriel = False
                return

    def gerer_bouton_annuler(self):
        self.window_parametre.close()

    #On peut seulement enregistrer si les test camera et alerte on réussi
    def gerer_bouton_enregistrer(self):
        #si test de caméra réussi
        if self._tester_camera:
            self._camera_valide = True
            if self.window_parametre.type.currentText() == "Choix":
                QMessageBox.warning(self.window_parametre, "Enregistrement", "Veuillez tester le service d'alerte pour pouvoir enregistrer.")
                self._alerte_valide = False
                return
            elif self.window_parametre.type.currentText() == "Texto":
                if self._tester_alerte_texto:
                    self._type_alerte = self.window_parametre.type.currentText()
                    self._account_id = self.window_parametre.txt_account_id.text()
                    self._api_key_id = self.window_parametre.txt_api_key_id.text()
                    self._api_key_secret = self.window_parametre.txt_api_key_secret.text()
                    self._num_exp = self.window_parametre.txt_num_expédition.text()
                    self._num_recep = self.window_parametre.txt_num_reception.text()
                    self._s3_name = self.window_parametre.txt_s3_name.text()
                    self._s3_key_id = self.window_parametre.txt_S3_key_id.text()
                    self._s3_key_secret = self.window_parametre.txt_S3_key_secret.text()
                    self._s3_end_point = self.window_parametre.txt_S3_end_point.text()
                    self._s3_region_name = self.window_parametre.txt_S3_region_name.text()
                else:
                    QMessageBox.warning(self.window_parametre, "Enregistrement", "Veuillez tester le service d'alerte pour pouvoir enregistrer.")
                    return
            elif self.window_parametre.type.currentText() == "Courriel":
                if self._tester_alerte_courriel:
                    self._type_alerte = self.window_parametre.type.currentText()
                    self._account_id = self.window_parametre.txt_account_id.text()
                    self._api_key_id = self.window_parametre.txt_api_key_id.text()
                    self._api_key_secret = self.window_parametre.txt_api_key_secret.text()                    
                    self._mail_exp = self.window_parametre.txt_mail_expédition.text()
                    self._mail_recep = self.window_parametre.txt_mail_reception.text()
                else:
                    QMessageBox.warning(self.window_parametre, "Enregistrement", "Veuillez tester le service d'alerte pour pouvoir enregistrer.")
                    return                    
            elif self.window_parametre.type.currentText() == "Les deux":
                if self._tester_alerte_courriel and self._tester_alerte_texto:
                    self._type_alerte = self.window_parametre.type.currentText()
                    self._account_id = self.window_parametre.txt_account_id.text()
                    self._api_key_id = self.window_parametre.txt_api_key_id.text()
                    self._api_key_secret = self.window_parametre.txt_api_key_secret.text()                    
                    self._num_exp = self.window_parametre.txt_num_expédition.text()
                    self._num_recep = self.window_parametre.txt_num_reception.text()
                    self._s3_name = self.window_parametre.txt_s3_name.text()
                    self._s3_key_id = self.window_parametre.txt_S3_key_id.text()
                    self._s3_key_secret = self.window_parametre.txt_S3_key_secret.text()
                    self._s3_end_point = self.window_parametre.txt_S3_end_point.text()
                    self._s3_region_name = self.window_parametre.txt_S3_region_name.text()
                    self._mail_exp = self.window_parametre.txt_mail_expédition.text()
                    self._mail_recep = self.window_parametre.txt_mail_reception.text()
                else:
                    QMessageBox.warning(self.window_parametre, "Enregistrement", "Veuillez tester le service d'alerte pour pouvoir enregistrer.")
                    return 
            self._url = self.window_parametre.txt_URL.text()
            self._nom_utilisateur = self.window_parametre.txt_nom_utilisateur.text()
            self._mdp = self.window_parametre.txt_mdp.text()
            if self.window_parametre.interval.currentText() == "0.5 sec":
                self._intervalle = 0.5
            elif self.window_parametre.interval.currentText() == "1 sec":
                self._intervalle = 1
            elif self.window_parametre.interval.currentText() == "2 sec":
                self._intervalle = 2
            elif self.window_parametre.interval.currentText() == "3 sec":
                self._intervalle = 3
            elif self.window_parametre.interval.currentText() == "4 sec":
                self._intervalle = 4  
            elif self.window_parametre.interval.currentText() == "5 sec":
                self._intervalle = 5                                                          
            self._sensibilite = self.window_parametre.sensibilite.currentText()
            self.window_parametre.close()
            self._camera_valide = True
            self._alerte_valide = True
            return                                            
        #si test caméra pas réussi
        else:
            self._camera_valide = False
            if self.window_parametre.type.currentText() == "Choix":
                QMessageBox.warning(self.window_parametre, "Enregistrement", "Veuillez tester la caméra et le service d'alerte pour pouvoir enregistrer.")
                self._alerte_valide = False
                return
            elif self.window_parametre.type.currentText() == "Texto":
                if self._tester_alerte_texto:
                    QMessageBox.warning(self.window_parametre, "Enregistrement", "Veuillez tester la caméra pour pouvoir enregistrer.")                  
                    self._alerte_valide = True
                    return 
                else:
                    QMessageBox.warning(self.window_parametre, "Enregistrement", "Veuillez tester la caméra et le service d'alerte pour pouvoir enregistrer.")                  
                    self._alerte_valide = False
                    return  
            elif self.window_parametre.type.currentText() == "Courriel":
                if self._tester_alerte_courriel:    
                    QMessageBox.warning(self.window_parametre, "Enregistrement", "Veuillez tester la caméra pour pouvoir enregistrer.")                  
                    self._alerte_valide = True
                    return 
                else:
                    QMessageBox.warning(self.window_parametre, "Enregistrement", "Veuillez tester la caméra et le service d'alerte pour pouvoir enregistrer.")                   
                    self._alerte_valide = False
                    return                                 
            elif self.window_parametre.type.currentText() == "Les deux":
                if not self._tester_alerte_courriel and not self._tester_alerte_texto:    
                    QMessageBox.warning(self.window_parametre, "Enregistrement", "Veuillez tester la caméra et le service d'alerte pour pouvoir enregistrer.")                  
                    self._alerte_valide = False
                    return 
                elif not self._tester_alerte_texto:
                    QMessageBox.warning(self.window_parametre, "Enregistrement", "Veuillez tester la ceméra et le service d'alerte de texto pour pouvoir enregistrer.")                  
                    self._alerte_valide = False
                    return   
                elif not self._tester_alerte_courriel:
                    QMessageBox.warning(self.window_parametre, "Enregistrement", "Veuillez tester la ceméra et le service d'alerte de courriel pour pouvoir enregistrer.")                  
                    self._alerte_valide = False
                    return                                      
                else:
                    QMessageBox.warning(self.window_parametre, "Enregistrement", "Veuillez tester la caméra pour pouvoir enregistrer.")                   
                    self._alerte_valide = True
                    return             

    #Envoyé infos qui sont enregistré donc déjà tester
    def get_infos_camera(self):
        return self._url, self._nom_utilisateur, self._mdp, self._intervalle, self._sensibilite
    def get_infos_alerte_texto(self):
        return self._account_id, self._api_key_id, self._api_key_secret, self._num_exp, self._num_recep, self._s3_name, self._s3_key_id, self._s3_key_secret, self._s3_end_point, self._s3_region_name
    def get_infos_alerte_courriel(self):
        return self._account_id, self._api_key_id, self._api_key_secret, self._mail_exp, self._mail_recep
    def get_infos_alerte_deux(self):
        return self._account_id, self._api_key_id, self._api_key_secret, self._mail_exp, self._mail_recep, self._num_exp, self._num_recep, self._s3_name, self._s3_key_id, self._s3_key_secret, self._s3_end_point, self._s3_region_name
    
    def centrer_fenetre_parametre(self) -> None:
        ecran = self.window_parametre.screen()
        if ecran is None:
            return
        zone_disponible = ecran.availableGeometry()
        # Force le calcul de la nouvelle taille avant de calculer la position
        self.window_parametre.adjustSize()
        taille = self.window_parametre.frameGeometry().size()

        x = zone_disponible.x() + (zone_disponible.width() - taille.width()) // 2
        y = zone_disponible.y() + (zone_disponible.height() - taille.height()) // 2
        # Empêche le haut de la fenêtre de dépasser en haut de l'écran
        y = max(zone_disponible.y(), y)

        self.window_parametre.move(x, y)
    
STYLE_VERT = """
    QPushButton {
        background-color: #2E7D32;
        color: #FFFFFF;
        border: 1px solid #1B5E20;
        border-radius: 6px;
        padding: 6px 14px;
        font-weight: bold;
    }
    QPushButton:hover {
        background-color: #388E3C;
    }
    QPushButton:pressed {
        background-color: #1B5E20;
    }
"""

STYLE_ROUGE = """
    QPushButton {
        background-color: #C62828;
        color: #FFFFFF;
        border: 1px solid #8E0000;
        border-radius: 6px;
        padding: 6px 14px;
        font-weight: bold;
    }
    QPushButton:hover {
        background-color: #D32F2F;
    }
    QPushButton:pressed {
        background-color: #8E0000;
    }
"""