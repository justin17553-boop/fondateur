"""Règles métier de l'atelier (docs/produit.md, R1 à R8). Aucune entrée-sortie ici."""

import re
import unicodedata
from datetime import date, datetime, timedelta

PRESTATIONS = (
    {"id": "crevaison", "nom": "Réparation de crevaison", "duree_min": 30, "prix_eur": 14},
    {"id": "reglage", "nom": "Réglage freins et vitesses", "duree_min": 45, "prix_eur": 25},
    {"id": "diagnostic", "nom": "Diagnostic avant réparation", "duree_min": 30, "prix_eur": 15},
    {"id": "revision", "nom": "Révision complète", "duree_min": 90, "prix_eur": 69},
)
IDS_PRESTATIONS = tuple(p["id"] for p in PRESTATIONS)
HEURES = ("09:00", "10:30", "14:00", "15:30", "17:00")
JOURS_OUVERTS = (1, 2, 3, 4, 5)  # mardi à samedi (lundi = 0)
CAPACITE = 2
HORIZON_JOURS = 30
DELAI = timedelta(minutes=60)
CONSERVATION_JOURS = 30
ALPHABET_REFERENCE = "23456789ABCDEFGHJKMNPQRSTUVWXYZ"

MESSAGES_CHAMPS = {
    "prestation": "Choisissez une prestation.",
    "date": "Choisissez une date d'ouverture, du mardi au samedi, dans les 30 jours.",
    "heure": "Choisissez un créneau encore disponible.",
    "nom": "Indiquez votre nom (2 à 60 caractères).",
    "telephone": "Indiquez un numéro français, par exemple 06 39 98 00 00.",
    "cle_envoi": "Rechargez la page et recommencez.",
}

ERREURS = {
    "requete_invalide": (400, "La demande est illisible."),
    "introuvable": (404, "Page introuvable."),
    "methode_refusee": (405, "Action non autorisée."),
    "creneau_complet": (409, "Ce créneau vient d'être complété. Choisissez-en un autre."),
    "cle_reutilisee": (409, "Rechargez la page et recommencez."),
    "taille_absente": (411, "La demande est trop volumineuse ou incomplète."),
    "taille_invalide": (413, "La demande est trop volumineuse ou incomplète."),
    "format_refuse": (415, "Format non accepté."),
    "saisie_invalide": (422, "Vérifiez les champs signalés."),
    "trop_de_demandes": (429, "Trop de demandes. Patientez une minute, puis réessayez."),
    "erreur_interne": (500, "Une erreur est survenue. Réessayez."),
}

_DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
_TELEPHONE = re.compile(r"0[1-9][0-9]{8}")
_UUID = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")


class Refus(Exception):
    """Refus prévu par le contrat : il devient tel quel une réponse d'erreur."""

    def __init__(self, nom, champs=None):
        super().__init__(nom)
        self.statut, self.message = ERREURS[nom]
        # 411 et 413 partagent le même code dans le contrat.
        self.code = "taille_invalide" if nom == "taille_absente" else nom
        self.champs = champs or {}

    def corps(self):
        return {"erreur": {"code": self.code, "message": self.message, "champs": self.champs}}


def refus_champs(*champs):
    return Refus("saisie_invalide", {champ: MESSAGES_CHAMPS[champ] for champ in champs})


def lire_date(texte):
    """Date réelle au format AAAA-MM-JJ, sinon None."""
    if not _DATE.fullmatch(texte):
        return None
    try:
        return date.fromisoformat(texte)
    except ValueError:
        return None


def est_ouvert(jour):
    return jour.weekday() in JOURS_OUVERTS


def dans_horizon(jour, aujourdhui):
    return 0 <= (jour - aujourdhui).days <= HORIZON_JOURS


def assez_tot(jour, heure, maintenant):
    debut = datetime.combine(jour, datetime.strptime(heure, "%H:%M").time())
    return debut - maintenant >= DELAI


def _nom(texte):
    # Catégories C* : contrôle, format (dont inversion du sens d'écriture), substituts.
    if any(unicodedata.category(c)[0] == "C" or unicodedata.category(c) in ("Zl", "Zp")
           for c in texte):
        return None
    if not 2 <= len(texte) <= 60 or not any(c.isalpha() for c in texte):
        return None
    return texte


def _telephone(texte):
    if len(texte) > 20:
        return None
    chiffres = re.sub(r"[\s.\-]", "", texte)
    if chiffres.startswith("+33"):
        chiffres = "0" + chiffres[3:]
    return chiffres if _TELEPHONE.fullmatch(chiffres) else None


def _cle(texte):
    texte = texte.lower()
    return texte if _UUID.fullmatch(texte) else None


_LECTEURS = {
    "prestation": lambda t: t if t in IDS_PRESTATIONS else None,
    "date": lambda t: t if lire_date(t) else None,
    "heure": lambda t: t if t in HEURES else None,
    "nom": _nom,
    "telephone": _telephone,
    "cle_envoi": _cle,
}


def analyser(donnees):
    """Contrôle la forme des champs : (valeurs normalisées, {champ: message}).

    L'agenda (R1, R3, R4) est à part, dans erreurs_agenda : un renvoi R5 doit
    retrouver sa réservation même quand le créneau n'est plus réservable.
    Un champ inconnu est signalé sous la clé "" : son nom n'est pas recopié.
    """
    propre, erreurs = {}, {}
    for champ, lire in _LECTEURS.items():
        brut = donnees.get(champ)
        valeur = lire(brut.strip()) if isinstance(brut, str) else None
        if valeur is None:
            erreurs[champ] = MESSAGES_CHAMPS[champ]
        else:
            propre[champ] = valeur
    if set(donnees) - set(_LECTEURS):
        erreurs[""] = "Champ non reconnu."
    return propre, erreurs


def erreurs_agenda(propre, maintenant):
    if "date" not in propre:
        return {}
    jour = lire_date(propre["date"])
    if not (dans_horizon(jour, maintenant.date()) and est_ouvert(jour)):
        return {"date": MESSAGES_CHAMPS["date"]}
    if "heure" in propre and not assez_tot(jour, propre["heure"], maintenant):
        return {"heure": MESSAGES_CHAMPS["heure"]}
    return {}
