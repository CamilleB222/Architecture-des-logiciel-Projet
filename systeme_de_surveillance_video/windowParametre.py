from PyQt6.QtWidgets import QComboBox, QGroupBox, QLabel, QLayout, QLineEdit, QPushButton, QVBoxLayout, QWidget, QGridLayout, QApplication, QHBoxLayout, QMenu
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QAction

import sys

class WindowParametre(QWidget):
    def __init__(self):
        super().__init__()
        
        self.setWindowTitle("Système de surveillance XCSVision")
        self.setFixedWidth(400)

        self.titre = QLabel("Paramètre")
        self.titre.setStyleSheet("font-size: 24px; font-weight: bold; margin-bottom: 0px;")

        self.groupe_camera = QGroupBox("Caméra")
        self.bouton_test_camera = QPushButton("Tester")
        self.label_URL = QLabel("URL : ")
        self.txt_URL = QLineEdit()
        self.label_nom_utilisateur = QLabel("Nom d'utilisateur")
        self.txt_nom_utilisateur = QLineEdit()
        self.label_mdp = QLabel("Mot de passe : ")
        self.txt_mdp = QLineEdit()
        self.label_interval = QLabel("Interval : ")
        self.interval = QComboBox()
        self.interval.addItems(["Choix", "0.5 sec", "1 sec", "2 sec", "3 sec", "4 sec", "5 sec", "10 sec"])
        self.label_senseibilite = QLabel("Sensibilité : ")
        self.sensibilite = QComboBox()
        self.sensibilite.addItems(["Choix", "Faible", "Élevée"])#Si sensibilité faible, il faut être sur à 100% du changement pour avoir alerte

        self.groupe_service_alerte = QGroupBox("Service d'alerte")
        self.bouton_test_alerte = QPushButton("Tester")
        self.menu = QMenu(self)
        self.action_texto = QAction("Texto",self)
        self.action_courriel = QAction("Courriel", self)
        self.action_deux = QAction("Les deux", self)
        self.menu.addAction(self.action_texto)
        self.menu.addAction(self.action_courriel)
        self.menu.addAction(self.action_deux)
        self.bouton_test_alerte.setMenu(self.menu)
        self.label_type = QLabel("Type d'alerte : ")
        self.type = QComboBox()
        self.type.addItems(["Choix", "Texto", "Courriel", "Les deux"])
        self.label_account_id = QLabel ("Account id : ")
        self.txt_account_id = QLineEdit()
        self.label_api_key_id = QLabel("Api key id : ")
        self.txt_api_key_id = QLineEdit()
        self.label_api_key_secret = QLabel("Api key secret : ")
        self.txt_api_key_secret = QLineEdit()
        self.label_mail_expedition = QLabel("Mail d'expédition : ")
        self.txt_mail_expédition = QLineEdit()
        self.label_mail_reception = QLabel("Mail de réception : ")
        self.txt_mail_reception = QLineEdit()
        self.label_num_expedition = QLabel("Numéro d'expédition : ")
        self.txt_num_expédition = QLineEdit()
        self.label_num_reception = QLabel("Numéro de réception : ")
        self.txt_num_reception = QLineEdit()
        self.label_image_texto = QLabel("Pour reçevoir l'image par texto, remplir les champs suivants : ")
        self.label_S3_name = QLabel("S3 name : ")
        self.txt_S3_name = QLineEdit()
        self.label_S3_key_id = QLabel("S3 key id : ")
        self.txt_S3_key_id = QLineEdit()
        self.label_S3_key_secret = QLabel("S3 key secret : ")
        self.txt_S3_key_secret = QLineEdit()
        self.label_S3_end_point = QLabel("S3 end point : ")
        self.txt_S3_end_point = QLineEdit()
        self.label_S3_region_name = QLabel("S3 region name : ")
        self.txt_S3_region_name = QLineEdit()

        #Groupe pour l'affichage selon la sélection
        self.infos_alerte_communs = [
            self.label_account_id,
            self.txt_account_id,
            self.label_api_key_id,
            self.txt_api_key_id,
            self.label_api_key_secret,
            self.txt_api_key_secret,
        ]
        
        self.infos_alerte_mail = [
            self.label_mail_expedition,
            self.txt_mail_expédition, 
            self.label_mail_reception,
            self.txt_mail_reception,                
        ]

        self.infos_alerte_texto = [
            self.label_num_expedition,
            self.txt_num_expédition,
            self.label_num_reception,
            self.txt_num_reception,
            self.label_image_texto,
            self.label_S3_name,
            self.txt_S3_name,
            self.label_S3_key_id,
            self.txt_S3_key_id,
            self.label_S3_key_secret,
            self.txt_S3_key_secret,
            self.label_S3_end_point,
            self.txt_S3_end_point,
            self.label_S3_region_name,
            self.txt_S3_region_name,
        ]
        
        self.bouton_annuler = QPushButton("Annuler")
        self.bouton_annuler.setFixedWidth(150)
        self.bouton_enregistrer = QPushButton("Enregistrer")
        self.bouton_enregistrer.setFixedWidth(150)

        self.grid_camera = QGridLayout(self.groupe_camera)
        self.grid_camera.addWidget(self.bouton_test_camera,0,0, Qt.AlignmentFlag.AlignLeft)
        self.grid_camera.addWidget(self.label_URL,1,0,Qt.AlignmentFlag.AlignRight)
        self.grid_camera.addWidget(self.txt_URL,1,1)
        self.grid_camera.addWidget(self.label_nom_utilisateur,2,0,Qt.AlignmentFlag.AlignRight)
        self.grid_camera.addWidget(self.txt_nom_utilisateur,2,1)
        self.grid_camera.addWidget(self.label_mdp,3,0,Qt.AlignmentFlag.AlignRight)
        self.grid_camera.addWidget(self.txt_mdp,3,1)
        self.grid_camera.addWidget(self.label_interval,4,0,Qt.AlignmentFlag.AlignRight)
        self.grid_camera.addWidget(self.interval,4,1)
        self.grid_camera.addWidget(self.label_senseibilite,5,0,Qt.AlignmentFlag.AlignRight)
        self.grid_camera.addWidget(self.sensibilite,5,1)


        self.grid_service_alerte = QGridLayout(self.groupe_service_alerte)
        self.grid_service_alerte.addWidget(self.bouton_test_alerte,0,0, Qt.AlignmentFlag.AlignLeft)
        self.grid_service_alerte.addWidget(self.label_type,1,0,Qt.AlignmentFlag.AlignRight)
        self.grid_service_alerte.addWidget(self.type,1,1)
        self.grid_service_alerte.addWidget(self.label_account_id,2,0,Qt.AlignmentFlag.AlignRight)
        self.grid_service_alerte.addWidget(self.txt_account_id,2,1)
        self.grid_service_alerte.addWidget(self.label_api_key_id,3,0,Qt.AlignmentFlag.AlignRight)
        self.grid_service_alerte.addWidget(self.txt_api_key_id,3,1)
        self.grid_service_alerte.addWidget(self.label_api_key_secret,4,0,Qt.AlignmentFlag.AlignRight)
        self.grid_service_alerte.addWidget(self.txt_api_key_secret,4,1)
        self.grid_service_alerte.addWidget(self.label_mail_expedition,5,0,Qt.AlignmentFlag.AlignRight)
        self.grid_service_alerte.addWidget(self.txt_mail_expédition,5,1)
        self.grid_service_alerte.addWidget(self.label_mail_reception,6,0,Qt.AlignmentFlag.AlignRight)
        self.grid_service_alerte.addWidget(self.txt_mail_reception,6,1)
        self.grid_service_alerte.addWidget(self.label_num_expedition,7,0,Qt.AlignmentFlag.AlignRight)
        self.grid_service_alerte.addWidget(self.txt_num_expédition,7,1)
        self.grid_service_alerte.addWidget(self.label_num_reception,8,0,Qt.AlignmentFlag.AlignRight)
        self.grid_service_alerte.addWidget(self.txt_num_reception,8,1)
        self.grid_service_alerte.addWidget(self.label_image_texto,9,0,1,2)
        self.grid_service_alerte.addWidget(self.label_S3_name,10,0,Qt.AlignmentFlag.AlignRight)
        self.grid_service_alerte.addWidget(self.txt_S3_name,10,1)
        self.grid_service_alerte.addWidget(self.label_S3_key_id,11,0,Qt.AlignmentFlag.AlignRight)
        self.grid_service_alerte.addWidget(self.txt_S3_key_id,11,1)
        self.grid_service_alerte.addWidget(self.label_S3_key_secret,12,0,Qt.AlignmentFlag.AlignRight)
        self.grid_service_alerte.addWidget(self.txt_S3_key_secret,12,1)
        self.grid_service_alerte.addWidget(self.label_S3_end_point,13,0,Qt.AlignmentFlag.AlignRight)
        self.grid_service_alerte.addWidget(self.txt_S3_end_point,13,1)
        self.grid_service_alerte.addWidget(self.label_S3_region_name,14,0,Qt.AlignmentFlag.AlignRight)
        self.grid_service_alerte.addWidget(self.txt_S3_region_name,14,1)

        self.Layout_bouton = QHBoxLayout()
        self.Layout_bouton.addWidget(self.bouton_annuler, Qt.AlignmentFlag.AlignLeft)
        self.Layout_bouton.addWidget(self.bouton_enregistrer, Qt.AlignmentFlag.AlignRight)

        self.layout_principal = QVBoxLayout()
        self.layout_principal.setSpacing(10)
        self.layout_principal.addWidget(self.titre, alignment=Qt.AlignmentFlag.AlignCenter)
        self.layout_principal.addWidget(self.groupe_camera)
        self.layout_principal.addWidget(self.groupe_service_alerte)
        self.layout_principal.addLayout(self.Layout_bouton)

        self.layout_principal.setSizeConstraint(QLayout.SizeConstraint.SetFixedSize)

        
        self.setLayout(self.layout_principal)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    fenetre = WindowParametre()
    fenetre.show()
    sys.exit(app.exec())