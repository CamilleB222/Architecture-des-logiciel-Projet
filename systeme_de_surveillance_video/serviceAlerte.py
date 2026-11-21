from abc import ABC, abstractmethod

class ServiceAlerte(ABC):

    @abstractmethod
    def GenererAlerte():
        pass

    @abstractmethod
    def EnvoyerAlerte():
        pass