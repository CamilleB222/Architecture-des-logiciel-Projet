from PyQt6.QtCore import QObject, pyqtSignal

class SignalUI(QObject):
    # Signal to indicate that an alert should be sent
    alerte_signal = pyqtSignal()

    def __init__(self):
        super().__init__()