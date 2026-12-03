from twilioMailAlerte import TwilioMailAlerte
from twilioMMSAlerte import TwilioMMSAlerte
from acquisitionImage import AcquisitionImage
from controleurWindow import ControleurWindow
from PyQt6.QtWidgets import QApplication
from PIL import Image
import sys
import os
from dotenv import load_dotenv
from mainControleur import MainControleur


def main():
    a : AcquisitionImage = AcquisitionImage("http://192.168.1.64/","admin","linux111")

    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)
        
    main_controleur : MainControleur = MainControleur()

    sys.exit(app.exec())

    #tc = a.connection_camera()
    #t = a.get_image()

    #img_t = Image.fromarray(t)
    #img_t.save("testCamera2.jpg", format="JPEG", quality=95)

    #load_dotenv()

    #account_sid = os.getenv("TWILIO_ACCOUNT_SID")
    #api_key_sid = os.getenv("TWILIO_API_KEY_SID")
    #api_key_secret = os.getenv("TWILIO_API_KEY_SECRET")
    #garage_key_id = os.getenv("GARAGE_KEY_ID")
    #garage_secret_key = os.getenv("GARAGE_SECRET_KEY")

    #if account_sid is None or api_key_sid is None or api_key_secret is None or garage_key_id is None or garage_secret_key is None:
    #    return
    

    #tma : TwilioMailAlerte = TwilioMailAlerte(account_sid, api_key_sid, api_key_secret, "test@servadanac.ca", "Test", "camille.barrette@hotmail.com", "Camille")
    #tmmsa : TwilioMMSAlerte = TwilioMMSAlerte(account_sid, api_key_sid, api_key_secret, "+18734379549", "+15812350888", "surveillance", garage_key_id, garage_secret_key, "https://s3.servadanac.ca", "garage")
    #tmmsa : TwilioMMSAlerte = TwilioMMSAlerte(account_sid, api_key_sid, api_key_secret, "+18734379549", "+15812350888", "surveillance")

    #img = Image.open("test.png")

    #tma.generer_alerte(img, "Test", "Test")
    #tma.envoyer_alerte()

    #tmmsa.generer_alerte(img, "Test", "Test")
    #tmmsa.envoyer_alerte()


if __name__ == "__main__":
    main()
