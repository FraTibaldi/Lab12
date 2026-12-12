from dataclasses import dataclass
from decimal import Decimal

from model.magazzino import Magazzino
# la durata non serve a risolvere l'esercizio
@dataclass
class Rotta:
    id_rotta : int
    magazzino1 : Magazzino
    magazzino2 : Magazzino
    distanza : float
    tipo_strada : str
    anno : int

    def __str__(self) -> str:
        return f"rotta tra {self.magazzino1} e {self.magazzino2}, distanza: {self.distanza}"
    def __hash__(self):
        return hash(self.id_rotta)