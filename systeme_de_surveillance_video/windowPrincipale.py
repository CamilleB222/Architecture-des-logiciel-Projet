from PyQt6.QtWidgets import QFrame, QLabel, QPushButton, QSizePolicy, QVBoxLayout, QWidget, QGridLayout, QApplication
from PyQt6.QtCore import Qt

import sys

class WindowPrincipale(QWidget):
    def __init__(self):
        super().__init__()
        
        self.setWindowTitle("Système de surveillance XCSVision")
        self.setFixedSize(800,500)

        self.label_camera = QLabel("Camera connecté : ")
        self.label_camera_nom = QLabel("Aucune")
        
        self.bouton_demarrer = QPushButton("Démarrer la surveillance")
        self.bouton_parametre = QPushButton("⚙️")
        self.bouton_parametre.setStyleSheet("""
            QPushButton{
                font-size : 22px;
                background : transparent;
                border : none;
            }
        """)

        self.label_image = QLabel("Attente d'une image...")
        self.label_image.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label_image.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )
        self.label_image.setMinimumSize(640, 360)
        self.label_image.setStyleSheet("""
            QLabel {
                border: 2px solid #000000;
                border-radius: 8px;
                background-color: #CCCCCC;
                color: #1F1F1F;
                font-size: 16px;
            }
        """)
        
        
        #self.cadre_video = QFrame()
        #self.cadre_video.setFrameShape(QFrame.Shape.Box)
        #self.cadre_video.setStyleSheet("""
        #    QFrame{
        #        background-color: #121212;
        #        border: 2px solid #444;
        #        border-radius: 8px;
        #    }
        #""")

        self.layout_entete = QGridLayout()
        self.layout_entete.addWidget(self.label_camera,0,0)
        self.layout_entete.setColumnStretch(0,0)
        self.layout_entete.addWidget(self.label_camera_nom,0,1)
        self.layout_entete.setColumnStretch(1,1)
        self.layout_entete.addWidget(self.bouton_demarrer,0,2,alignment=Qt.AlignmentFlag.AlignLeft)
        self.layout_entete.setColumnStretch(2,0)
        self.layout_entete.addWidget(self.bouton_parametre,0,3)
        self.layout_entete.setColumnStretch(3,0)

        self.layout_principal = QVBoxLayout()
        self.layout_principal.addLayout(self.layout_entete)
        self.layout_principal.addWidget(self.label_image, alignment=Qt.AlignmentFlag.AlignCenter)

        self.setLayout(self.layout_principal)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    fenetre = WindowPrincipale()
    fenetre.show()
    sys.exit(app.exec())