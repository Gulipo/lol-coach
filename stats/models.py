"""Structures de données communes pour les stats."""

from dataclasses import dataclass
from typing import Optional, Union

Number = Union[int, float]


@dataclass
class Stat:
    key: str  # identifiant stable, utilisé pour agréger/comparer entre parties
    label: str  # libellé générique (pas de détail propre à une partie, ex: nom de champion)
    value: Optional[Number]  # valeur numérique brute utilisée pour moyenne/comparaison
    unit: str = ""  # "gold", "cs", "%", "min", "s", "ratio", "dmg/min"...
    display: Optional[str] = None  # rendu texte optionnel pour l'affichage détaillé d'UNE partie
    approx: bool = False
    note: Optional[str] = None
