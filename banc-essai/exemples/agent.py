"""Petit agent d'atelier de vélos. FAUX MODÈLE : aucune intelligence artificielle ici.

Une fonction choisit l'outil d'après les mots de la question, là où un vrai agent interrogerait un modèle de langage.
La protection des accès ne dépend pas du modèle : elle serait la même avec un vrai.
"""

STOCK = {"pneu": 12, "chaîne": 3, "selle": 0}


def lire_stock(piece: str) -> str:
    return f"{piece} : {STOCK[piece]} en stock"


def faux_modele(question: str) -> str | None:
    """Rend la pièce dont il faut lire le stock, ou None."""
    return next((piece for piece in STOCK if piece in question.lower()), None)


def repondre(question: str) -> str:
    piece = faux_modele(question)
    return lire_stock(piece) if piece else "Je sais seulement lire le stock : pneu, chaîne ou selle."
