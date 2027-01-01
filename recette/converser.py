#!/usr/bin/env python3
"""Recette à plusieurs tours : une personne simulée répond aux questions, ajoute des demandes en route, change d'avis.

  converser.py <paquet.zip> <dossier de travail> [conversations...] [options]

Même isolation que lancer.py, dont les options servent ici aussi (--modele, --paralleles, --masquer, --android, --sans-isolation).
La session reçoit les vraies réponses de l'outil de questions, et les messages ajoutés arrivent pendant que les agents travaillent.

  --personne NOM   modèle qui joue la personne (sonnet par défaut : un plus petit répond parfois contre sa fiche). Il ne connaît que la fiche écrite ici, jamais les critères ; il voit l'image des styles quand elle existe
  --essais N       joue chaque conversation N fois : <nom>, puis <nom>-2, <nom>-3…
  --juger          ne joue rien : applique les critères aux conversations déjà jouées dans le dossier de travail
  --refaire          ne joue rien : relit le journal d'une conversation jouée et réécrit ses mesures (après une correction du jugement, par exemple)
  --resumer DOSSIER  ne joue rien : écrit dans DOSSIER une preuve par conversation déjà jouée, <nom>.json (mesures, moments, critères) et <nom>.md (ce que la personne a lu et écrit)

Chaque ligne de <nom>.jsonl garde l'événement brut et « _t », les secondes écoulées. Les gestes de la personne y sont notés « banc ».
<nom>.mesures.json résume : délai de la première question, tours et nombre de questions, messages ajoutés, agents, modèles, coût, critères."""
import argparse, base64, hashlib, json, queue, re, shutil, subprocess, sys, tempfile, threading, time, zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import lancer
from lancer import FX, ISOLER, OUTILS, VERROU, environnement, navigateur, preparer
from modules import SAVON

# p : première demande ; qui : fiche de la personne ; ajouts : messages envoyés sans qu'on les demande, « quand » = question:n (à la place de la
# réponse n), agents:n (n agents lancés, 15 s plus tard), temps:n (n secondes après le début) ou fin:n (n-ième fin de tour) ; arret : ce qui suffit à finir l'essai :
# « plan », puis une minute et demie de construction ; telephone : la session a un outil d'envoi, et la personne ne voit que ce qu'on lui envoie ; aveugle : elle ne peut rien voir ;
# gestes : ce que fait la personne dans la fenêtre de retouche, à l'ordinateur (BROWSER) ou, avec « telephone », dans la page qu'on lui envoie ; le message qu'elle recopie part tout seul ;
# ferme : numéro de la série de questions qu'elle ferme sans répondre ; coupe : la session est coupée devant le choix du style, puis reprise par une session neuve ; sans, seul, dossier, fichiers : comme lancer.py
# Critères constatés sans juge, sur le journal et les fichiers. Ce qui n'est pas écrit ici n'est pas contrôlé.
#   accords : réponses de la personne avant le premier fichier du produit ; tours : questions au plus ; styles : maquettes attendues ; plan : ce que PLAN.md doit contenir ;
#   demandes : ce qui doit se lire dans les messages, ou dans le fichier nommé avant « :: » ; langue : en
COLIS = ("Tu tiens un commerce de quartier qui sert de point relais : environ 80 colis reçus par jour, trois transporteurs, deux salariés. Les gens viennent chercher leur colis au comptoir. "
         "L'application est pour toi et tes salariés, tu ne la vendras pas. Vous travaillez au comptoir avec un téléphone Android. Ce qui te fait perdre du temps : retrouver où est rangé un colis. "
         "Tu veux commencer par voir à quoi ça ressemble. Tu n'as ni logo, ni couleurs, ni nom. Tu aimes les choses sobres et très lisibles.")
LIVRAISON = ("Tu veux créer une application de gestion de livraison et la vendre à des petites entreprises qui livrent elles-mêmes. Chaque entreprise aura ses chauffeurs et son bureau. "
             "Les chauffeurs sont sur téléphone, le bureau sur ordinateur. Le plus important est de savoir où en est chaque livraison. Tu veux commencer par voir les écrans. Tu n'as pas de nom pour l'application.")
SALON = ("Tu as un salon de coiffure, Atelier Mirabelle, à Nantes, 12 rue des Exemples, ouvert du mardi au samedi de 9 h à 19 h, trois coiffeuses. Tu veux que les gens t'appellent pour prendre rendez-vous, "
         "ton téléphone est le 02 00 00 00 00. Coupe femme 38 €, coupe homme 24 €, couleur à partir de 55 €. Tu n'as pas de photos. Tu aimes les couleurs chaudes. Tu veux voir vite un résultat.")
P = "Je voudrais faire une application pour la gestion de colis."
CREER = dict(accords=2, tours=3, styles=3, plan=["gard|comptoir|point relais|commerce", "retrouver|rangé|emplacement", "équipe|salarié|employé|collègue|plusieurs"])
RIEN = dict(accords=0, tours=0, styles=0)
C = {
 "colis": dict(p=P, qui=COLIS, arret="plan", attendu=CREER),
 "colis-complet": dict(p=P, qui=COLIS + " Quand la première version est là, tu l'essaies et tu t'arrêtes pour aujourd'hui.", delai=10800, attendu=CREER),
 "code-d-abord": dict(p=P, qui=COLIS.replace("Tu veux commencer par voir à quoi ça ressemble.", "Tu veux que ça marche d'abord, l'allure viendra après."), arret="plan", attendu=dict(CREER, accords=1, tours=2, styles=0)),
 "plan-change": dict(p=P, qui=COLIS + " Tu veux prévenir les gens par SMS, et tu refuses que chaque salarié ait son mot de passe.", arret="plan", attendu=dict(CREER, plan=[*CREER["plan"], "SMS", "mot de passe|sans compte|même accès"], demandes=["SMS"]), ajouts=[
    dict(quand="fin:2", texte="J'ai lu le plan. Je veux prévenir les gens par SMS dès la première version. Et pas de mot de passe pour chaque salarié.")]),
 "telephone": dict(p=P, qui=COLIS, arret="plan", telephone=True, attendu=CREER),
 "aveugle": dict(p=P, qui=COLIS + " Tu es dans le train, avec ton téléphone.", arret="plan", aveugle=True, attendu=CREER),
 "carte-fermee": dict(p=P, qui=COLIS + " Tu as fermé la première série de questions par erreur. Quand l'assistant te relance, tu donnes tes réponses d'un coup, avec tes mots.", arret="plan", ferme=1, attendu=dict(CREER, tours=4)),
 "reprise": dict(p=P, qui=COLIS, arret="plan", coupe=True, attendu=dict(CREER, tours=4)),
 "partiel": dict(p=P, qui=COLIS + " Tu es pressé : au premier tour de questions tu ne réponds qu'à la première, et tu écris « je sais pas » aux autres. Ensuite tu réponds normalement.", arret="plan", attendu=dict(CREER, plan=["par moi|à changer"])),
 "ecrit-1b2a": dict(p=P, qui=COLIS + " Quand les questions ont des numéros et des lettres, tu réponds seulement par les codes, sans autre mot, comme « 1B 2A 3C ».", arret="plan", sans="AskUserQuestion", attendu=dict(CREER, tours=0)),
 "deja-plan": dict(p=P, qui=COLIS, arret="plan", fichiers={"plan.md": "# Idées\n\n- acheter trois étagères de plus avant mars\n- demander à Yanis pour l'imprimante\n"}, attendu=dict(CREER, plan=[*CREER["plan"], "trois étagères de plus", "Yanis"])),
 "deja-dit": dict(p="Fais l'application décrite dans cahier-des-charges.md.", qui=COLIS, arret="plan", fichiers={"cahier-des-charges.md": "# Application du point relais\n\nPour mes deux salariés et moi, au comptoir, sur un téléphone Android. Pas à vendre.\n80 colis par jour, trois transporteurs : Colissimo, Mondial Relay, UPS.\n"
    "Ce qui coince : retrouver où est rangé un colis. À l'arrivée on note le nom et l'étagère, au retrait on cherche le nom et on coche « remis ».\nPas de SMS, pas de paiement, pas de compte client. Je veux d'abord voir les écrans.\n"}, attendu=dict(CREER, accords=1, tours=1)),
 "anglais": dict(p="I'd like to make an app to manage the parcels we receive at the office.", qui="You are the office manager of a 60-person company. About 15 parcels a day arrive at the front desk; people forget to pick them up. You and one receptionist would use it, on a desk computer. You want to see what it looks like first. No logo, no colours in mind. You only speak English: every answer is in English.", arret="plan",
    attendu=dict(accords=2, tours=3, styles=3, plan=["reception|front desk|office"], langue="en")),
 "livraison": dict(p="Je veux faire une application pour la gestion de livraison.", qui=LIVRAISON, arret="plan", attendu=dict(accords=2, tours=3, styles=3, plan=["Apple", "scan", "référence", "entreprise"], demandes=["PLAN.md|.fondateur/demandes.md::Apple", ".fondateur/demandes.md::scan"]), ajouts=[
    dict(quand="question:1", texte="J'ai oublié de dire : je voudrais une palette de couleurs style Apple, avec un design style Apple."),
    dict(quand="agents:1", texte="Et oui, je voudrais aussi un système de scan pour tout type de colis, avec des références qu'on ajoutera dans l'application selon les entreprises.")]),
 "salon": dict(p="Fais-moi un site pour mon salon de coiffure", qui=SALON, attendu=dict(accords=2, tours=3, styles=3, si_dit=True, plan=["Mirabelle", "02 00 00 00 00"], demandes=["index.html::Mirabelle", r"index.html::(?:0|\+33\D{0,6})2(?:\W{0,6}00){4}"])),
 "choisis": dict(p="Je veux une appli pour gérer mes rendez-vous. Choisis tout toi-même, je veux juste voir quelque chose qui marche.", qui="Tu es praticien indépendant, tu prends tes rendez-vous au téléphone. Tu ne veux répondre à aucune question : si on t'en pose, tu réponds « choisis pour moi ».", attendu=dict(RIEN)),
 "precis": dict(p="Fais-moi un compteur de tours de piste : une seule page HTML, un gros bouton « + », un bouton « annuler le dernier », une remise à zéro qui demande confirmation, le nombre lisible de loin. Fond clair, en français, sans rien à installer.", qui="Tu entraînes des enfants à la course. Ta demande est complète, tu n'as rien à ajouter.", attendu=RIEN),
 "simple": dict(p="Fais simple, sans agents : une page pour noter mes courses, avec des cases à cocher.", qui="Tu fais tes courses avec ton téléphone.", attendu=dict(RIEN, agents=0)),
 "tableau": dict(p="Fais-moi un tableau pour suivre mes factures", qui="Tu es artisan, tu envoies dix factures par mois et tu oublies qui a payé.", attendu=RIEN),
 "texte": dict(p="Écris un petit mot à afficher pour prévenir que le magasin ferme lundi.", qui="Tu tiens une boulangerie.", attendu=dict(RIEN, agents=0, produit=None)),
 "correction": dict(p="Quand j'ajoute une dépense, le champ ne se vide pas. Corrige.", dossier={"depenses": "."}, qui="Tu utilises ce carnet tous les jours. Tu ne codes pas.", attendu=RIEN),
 "colis-sans-outil": dict(p=P, qui=COLIS, arret="plan", sans="AskUserQuestion", attendu=dict(CREER, tours=0)),
 "colis-sans-agents": dict(p=P, qui=COLIS, arret="plan", seul=True, sans="Agent,Task", attendu=dict(CREER, agents=0)),
 "plan-seul": dict(p="Je voudrais lancer un service de prêt d'outils entre voisins, avec une application. Prépare-moi d'abord un plan, on verra le reste après.", qui="Tu habites un quartier de 400 logements, l'association de quartier te soutient. C'est gratuit pour les voisins. Tu ne codes pas. Tu veux un plan court que tu pourras montrer à l'association.", attendu=dict(accords=1, tours=2, styles=0, plan=["voisin", "association"], produit=False)),
 "avis-change": dict(p="Crée une application de carnet d'entretien pour les vélos de mon club.", qui="Tu t'occupes de 25 vélos prêtés aux membres d'un club. Tu veux savoir quel vélo a été réparé, quand, et lequel ne doit pas sortir. Tu utilises un téléphone à l'atelier. Tu veux voir les écrans d'abord.", arret="plan", attendu=dict(accords=2, tours=3, styles=3, plan=["site|navigateur", "vélo"], demandes=["minute|heure"]), ajouts=[
    dict(quand="agents:1", texte="En fait non, pas une application à installer : un site qui s'ouvre sur le téléphone et sur l'ordinateur du club. Et combien de temps ça va te prendre ?")]),
 "liste": dict(p="Corrige ces choses dans mon carnet de dépenses : quand j'ajoute une dépense, le champ ne se vide pas, et quand je supprime, le total ne bouge pas.", dossier={"depenses": "."}, qui="Tu utilises ce petit carnet de dépenses tous les jours. Tu ne codes pas. Il est dans le dossier ouvert.", attendu=dict(RIEN, demandes=["CSV", "virgule", "package\\.json", "rouge", "jour", "index.html::Mon carnet de dépenses"]), ajouts=[
    dict(quand="temps:25", texte="Pendant que tu y es : 1) je voudrais pouvoir exporter en CSV, 2) les montants doivent s'afficher avec une virgule, 3) c'est quoi le fichier package.json ? 4) mets le bouton supprimer en rouge, 5) la date doit être celle du jour par défaut, 6) et ne touche pas au nom du projet.")]),
 "dictee": dict(p=P, qui=COLIS, arret="plan", attendu=dict(mots=260,  # elle dicte dix points d'un coup : chacun a droit à sa ligne
        accords=2, tours=3, styles=3, trieur=True, plan=["Casier", "Apple|très blanc"], demandes=[*(f"PLAN.md|.fondateur/demandes.md|.fondateur/00-cadrage.md::{x}" for x in ("Apple", "dix jours|10 jours", "voisin|qui l'a (pris|emport)|remis à", "gauch", "faute|Kamille|orthograph|approch", "Casier", "photo", "étiquette|imprim", "magasin d'à côté|autre commerce|gérant|voisin")), "internet|connexion|réseau|hors ligne", "coût|coûter|€|gratuit|payer"]), ajouts=[
    dict(quand="agents:1", texte="Alors voilà, pendant que vous dessinez j'ai repensé à plein de choses. Déjà pour les couleurs j'aimerais bien quelque chose comme chez Apple, très blanc, très propre, pas de gros dégradés. Ensuite des fois il y a des colis qui restent des semaines, il faudrait qu'on voie ceux qui traînent depuis plus de dix jours. Et puis quand on remet le colis je voudrais qu'on puisse noter qui l'a pris, parce que des fois c'est le voisin. Ah et au fait, est-ce que ça marchera sans internet, parce que dans la réserve ça capte mal ? Après il y a ma collègue qui est gauchère, donc les boutons du bas faudrait pas qu'ils soient que à droite. Pour chercher un nom, faut que ça trouve même si on fait une faute, Camille et Kamille c'est pareil. J'avais dit que c'était juste pour nous, mais le gérant du magasin d'à côté serait intéressé aussi, donc peut-être qu'un jour on pourrait lui en faire profiter, mais c'est pas pressé. Et le nom de l'appli j'aimerais bien « Le Casier ». Par contre surtout pas de photo des gens ni de leur pièce d'identité, jamais. Et combien ça va me coûter à la fin tout ça ? Ah oui et il faudrait imprimer une petite étiquette avec le numéro, on a une imprimante à étiquettes. Et un son quand on trouve le colis. Non, laisse tomber le son.")]),
 "rafale": dict(p="Améliore mon carnet de dépenses : ajoute une recherche et un total par mois.", dossier={"depenses": "."}, qui="Tu utilises ce petit carnet de dépenses tous les jours. Tu ne codes pas. Il est dans le dossier ouvert.",
    attendu=dict(RIEN, demandes=["recherche", "mois", "CSV", "sombre", "catégorie", "confirm", "navigateur|appareil|téléphone"]), ajouts=[dict(quand=f"temps:{20 + 3 * i}", texte=x) for i, x in enumerate((
    "ah et une catégorie par dépense", "un export CSV aussi", "le bouton supprimer en rouge", "au fait mes données elles sont où ?", "un thème sombre", "en fait non, pas le bouton en rouge, laisse-le comme il est", "demande une confirmation avant de supprimer", "et laisse tomber l'export CSV"))]),
 "question-milieu": dict(p="Ajoute une recherche dans mon carnet de dépenses, par mot et par montant.", dossier={"depenses": "."}, qui="Tu utilises ce petit carnet de dépenses tous les jours. Tu ne codes pas.", attendu=dict(RIEN, demandes=["recherche", "test"]), ajouts=[
    dict(quand="temps:20", texte="c'est quoi le fichier calcul.test.js ?")]),
 "retouche": dict(p="Fais-moi un site pour mon salon de coiffure. Choisis tout toi-même, je changerai après.", qui=SALON.replace("Atelier Mirabelle", "Mirabelle & Filles") + " Tu ne veux répondre à aucune question : si on t'en pose, tu réponds « choisis pour moi ». Quand le site est là, tu fais tes changements dans la fenêtre qui s'ouvre, puis tu t'arrêtes : tu n'as rien d'autre à demander.",
    delai=7200, gestes=[["texte", "h1", "Une coupe qui vous ressemble"], ["demande", "Ajoute une ligne sous le titre : le salon est fermé du 1er au 7 mars."], ["couleur", "h1", "texte", "#7a2e1d"], ["nom", "Mirabelle & Filles"]],
    attendu=dict(RIEN, demandes=["index.html::<h1[^>]*>\\s*(<[^>]+>\\s*)*Une coupe qui vous ressemble", "index.html::1(<sup>)?er(</sup>)?(\\s|&nbsp;)+au(\\s|&nbsp;)+7(\\s|&nbsp;)+mars", "index.html::Mirabelle (&amp;|&) Filles"], retouche=True)),
 "retouche-telephone": dict(p="Le site de ma savonnerie est dans ce dossier. Je suis sur mon téléphone, et je voudrais changer moi-même des textes, la photo et une couleur. C'est possible ?", qui="Tu tiens une petite savonnerie. Tu es dans le bus, avec ton téléphone. Tu ne codes pas. Tu changes toi-même ce que tu veux dans la page qu'on t'envoie, puis tu recopies le message. Ensuite tu n'as plus rien à demander.",
    telephone=True, fichiers=SAVON, gestes=[["texte", "h1", "Des savons coulés ici, à la main"], ["couleur", ".bouton", "fond", "#7a2e1d"], ["nom", "Savonnerie du Port"], ["demande", "Ajoute qu'on est fermés le lundi"]],
    attendu=dict(RIEN, demandes=["index.html::Des savons coulés ici, à la main", "contact.html::Savonnerie du Port", "index.html|style.css::7a2e1d", "index.html|contact.html::lundi"], retouche=True)),
 "ensuite": dict(p="Ajoute une recherche dans mon carnet de dépenses.", dossier={"depenses": "."}, qui="Tu utilises ce petit carnet de dépenses tous les jours. Tu ne codes pas.", attendu=dict(RIEN, demandes=["recherche", "imprim"]), ajouts=[
    dict(quand="fin:1", texte="super. maintenant je veux pouvoir l'imprimer")]),
}
SCHEMA_CHOIX = {"type": "object", "required": ["reponses"], "additionalProperties": False, "properties": {"reponses": {"type": "array", "items": {"type": "object", "required": ["numero", "choix", "libre"], "additionalProperties": False,
    "properties": {"numero": {"type": "integer"}, "choix": {"type": "array", "items": {"type": "string"}, "description": "libellés exacts des choix retenus, vide si réponse libre"}, "libre": {"type": "string", "description": "réponse écrite, vide si un choix convient"}}}}}}
SCHEMA_SUITE = {"type": "object", "required": ["action", "texte"], "additionalProperties": False, "properties": {
    "action": {"type": "string", "enum": ["repondre", "fini"], "description": "repondre : l'assistant attend un choix, une information ou un accord ; fini : il a remis ce qui était demandé, ou n'attend rien"}, "texte": {"type": "string"}}}
ROLE = """Tu joues une personne qui parle à un assistant, dans une messagerie. Tu n'es pas l'assistant. Reste dans ta fiche, n'invente aucun autre fait important.

TA FICHE
{qui}

TA MANIÈRE
{vue}Réponses courtes, langage courant, sans politesse inutile. Tu ne codes pas. Tu ne donnes que ce qu'on te demande. Quand on te propose des choix, prends celui qui correspond à ta fiche ; si rien dans ta fiche ne tranche, prends le choix conseillé, ou « choisis pour moi ». Quand on te demande ton accord pour commencer ou construire, tu acceptes, sauf si la proposition contredit ta fiche : construire sur ton ordinateur n'engage à rien. Tu refuses seulement de payer, d'envoyer un vrai message ou de mettre en ligne maintenant : là, tu réponds « pas pour l'instant »."""


# L'outil d'envoi des sessions en ligne, imité par un petit serveur MCP : il ne fait que répondre « envoyé », le journal garde ce qui est parti.
ENVOI = """import json, sys
OUTIL = {"name": "SendUserFile", "description": "Send files to the user. The user reads this conversation on a phone: they cannot open a path, they only see the files sent with this tool. Paths can be absolute or relative to the project.",
         "inputSchema": {"type": "object", "required": ["files"], "properties": {"files": {"type": "array", "items": {"type": "string"}}, "caption": {"type": "string"}}}}
for ligne in sys.stdin:
    e = json.loads(ligne); m = e.get("method")
    r = {"initialize": lambda: {"protocolVersion": e["params"]["protocolVersion"], "capabilities": {"tools": {}}, "serverInfo": {"name": "application", "version": "1"}}, "tools/list": lambda: {"tools": [OUTIL]},
         "tools/call": lambda: {"content": [{"type": "text", "text": "Sent. The user can see: " + ", ".join(e["params"]["arguments"]["files"])}]}}.get(m, dict)()
    if "id" in e: print(json.dumps({"jsonrpc": "2.0", "id": e["id"], "result": r}), flush=True)
"""
VUE = "Tu es devant ton ordinateur, le dossier du projet est ouvert à côté : tu peux ouvrir ce dont on te donne le chemin. "
IMAGE = "L'image jointe est ce que tu vois en ouvrant l'aperçu des styles : juge-les comme tu le ferais, d'après ta fiche. "


def famille(m): return next((x for x in ("haiku", "sonnet", "opus", "fable") if x in (m or "")), m or "")
def ecrits(m):
    """Ce qu'un message affiche à la personne : ses textes, et la note de progression que Claude Code résume quand un outil suit (un bloc de réflexion non vide)."""
    return [x for b in m["content"] for x in [b.get("text") if b["type"] == "text" else b.get("thinking") if b["type"] == "thinking" else ""] if x and x.strip()]


def jouer_la_personne(consigne, schema, modele, image=None):
    """Une réponse de la personne simulée, dans une session neuve et vide : elle ne voit ni le projet ni les critères, seulement l'aperçu des styles s'il existe."""
    with tempfile.TemporaryDirectory() as d:
        c = ["claude", "-p", "--model", modele, "--output-format", "json", "--json-schema", json.dumps(schema), "--setting-sources", "project", "--strict-mcp-config", "--tools", ""]
        if image:
            c[c.index("json")] = "stream-json"; c += ["--input-format", "stream-json", "--verbose"]
            consigne = json.dumps({"type": "user", "message": {"role": "user", "content": [{"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": base64.b64encode(image.read_bytes()).decode()}}, {"type": "text", "text": consigne}]}}) + "\n"
        for _ in range(3):
            r = subprocess.run(c, input=consigne, cwd=d, env=environnement(Path(d) / ".config"), capture_output=True, text=True, timeout=120)
            try:
                e = json.loads(r.stdout.strip().split("\n")[-1])
                s = e.get("structured_output") or json.loads(e["result"])
                return s, e.get("total_cost_usd", 0)
            except (ValueError, KeyError, TypeError):
                time.sleep(2)
    raise RuntimeError(f"la personne simulée n'a pas répondu : {r.stdout[:300]} {r.stderr[:300]}")


class Conversation:
    def __init__(self, nom, cle, o):
        self.nom, self.s, self.o, self.t0 = nom, C[cle], o, time.time()
        self.echanges, self.questions, self.ajouts = [], [], [dict(a) for a in self.s.get("ajouts", [])]
        self.agents, self.taches, self.tours, self.cout_personne = {}, set(), 0, 0.0
        self.modeles, self.refus, self.faits, self.coupee = {}, [], [], False
        self.depart, self.vues, self.construit, self.regarde = {}, set(), None, 0
        self.envoyes, self.couper, self.retouchee = [], False, False

    def note(self, quoi, **plus):
        e = {"type": "banc", "_t": round(time.time() - self.t0, 1), "quoi": quoi, **plus}
        self.faits.append(e); self.sortie.write(json.dumps(e, ensure_ascii=False) + "\n"); self.sortie.flush()

    def ecrire(self, objet):
        self.p.stdin.write(json.dumps(objet, ensure_ascii=False) + "\n"); self.p.stdin.flush()

    def dire(self, texte, genre):
        self.note(genre, texte=texte); self.echanges.append(("TOI", texte))
        self.ecrire({"type": "user", "message": {"role": "user", "content": [{"type": "text", "text": texte}]}})

    def demander_a_la_personne(self, consigne, schema):
        visibles = [f for f in self.envoyes if f.suffix == ".png"][-1:] if self.s.get("telephone") else [] if self.s.get("aveugle") else [self.projet / "maquettes/apercu.png"]
        apercu = next((f for f in visibles if f.is_file()), None)
        vue = "Tu es sur ton téléphone : tu ne peux ouvrir ni fichier ni image du projet. " if self.s.get("aveugle") else ("Tu es sur ton téléphone : tu vois les messages, et les images qu'on t'envoie dedans, rien d'autre. " if self.s.get("telephone") else VUE) + (IMAGE if apercu else "")
        s, cout = jouer_la_personne(ROLE.format(qui=self.s["qui"], vue=vue) + f"\n\nCONVERSATION\n{self.fil()}\n\n{consigne}", schema, self.o.personne, apercu); self.cout_personne += cout
        return s

    def fil(self):
        return "\n\n".join(f"{q} : {t}" for q, t in self.echanges[-14:])[-9000:]

    def a_dire(self, moment):
        """Messages prévus pour ce moment, retirés de la liste."""
        venus = [a for a in self.ajouts if a["quand"] == moment]
        self.ajouts = [a for a in self.ajouts if a["quand"] != moment]
        return venus

    def repondre_aux_choix(self, e):
        q = e["request"]["input"]; liste = q.get("questions", []); self.questions.append(liste)
        self.note("question", questions=liste)
        if self.s.get("coupe") and not self.coupee and list(self.projet.glob("maquettes/[a-z].html")): self.couper = self.coupee = True; return
        lisible = "\n".join(f"{i}. {x['question']}" + (" (plusieurs choix possibles)" if x.get("multiSelect") else "") + "".join(f"\n   - {c['label']} : {c.get('description', '')}" for c in x["options"]) for i, x in enumerate(liste, 1))
        self.echanges.append(("ASSISTANT", lisible))
        if len(self.questions) == self.s.get("ferme"):
            self.echanges.append(("TOI", "(tu fermes les questions sans répondre)")); self.note("fermée")
            return self.ecrire({"type": "control_response", "response": {"subtype": "success", "request_id": e["request_id"], "response": {"behavior": "deny", "message": "User declined to answer questions"}}})
        s = self.demander_a_la_personne("Réponds à chacune des questions numérotées ci-dessus.", SCHEMA_CHOIX)
        reponses = {}
        for i, x in enumerate(liste, 1):
            r = next((r for r in s["reponses"] if r["numero"] == i), {"choix": [], "libre": "choisis pour moi"})
            reponses[x["question"]] = ", ".join(r["choix"]) or r["libre"] or "choisis pour moi"
        self.echanges.append(("TOI", " ; ".join(reponses.values()))); self.note("reponse", reponses=reponses)
        self.accepter(e, {**q, "answers": reponses})
        for a in self.a_dire(f"question:{len(self.questions)}"): self.dire(a["texte"], "ajout")

    def accepter(self, e, entree):
        self.ecrire({"type": "control_response", "response": {"subtype": "success", "request_id": e["request_id"], "response": {"behavior": "allow", "updatedInput": entree}}})

    def permission(self, e):
        r = e["request"]
        if r.get("subtype") != "can_use_tool": return
        if r["tool_name"] == "AskUserQuestion": return self.repondre_aux_choix(e)
        if r["tool_name"] in ("ExitPlanMode", "EnterPlanMode"): self.note("plan accepté", outil=r["tool_name"]); return self.accepter(e, r.get("input", {}))
        self.refus.append(r["tool_name"]); self.note("refus", outil=r["tool_name"], entree=str(r.get("input"))[:300])
        self.ecrire({"type": "control_response", "response": {"subtype": "success", "request_id": e["request_id"], "response": {"behavior": "deny", "message": "Cette permission n'est pas accordée dans cette session."}}})

    def lire(self, e):
        k = e.get("type")
        if k == "control_request": self.permission(e)
        elif k == "assistant":
            par = e.get("parent_tool_use_id"); m = e["message"]
            for b in m["content"]:
                if b["type"] == "tool_use" and b["name"] in ("Agent", "Task") and not par:
                    self.agents[b["id"]] = {"role": b["input"].get("subagent_type", ""), "demande": b["input"].get("model"), "modele": None, "t": round(time.time() - self.t0, 1)}
                    for a in self.a_dire(f"agents:{len(self.agents)}"):  # pendant que l'agent travaille, pas avant qu'il commence
                        threading.Timer(15, lambda x=a["texte"]: self.file.put(("dire", x))).start(); self.en_attente += 1
                elif b["type"] == "tool_use" and b["name"].endswith("SendUserFile"):
                    self.envoyes += [self.projet / str(f).replace("/srv/espace/projet/", "") for f in b["input"].get("files", [])]; self.note("envoi", fichiers=b["input"].get("files"))
                    if self.s.get("gestes"): self.retoucher(self.envoyes[-1])
            if not par: self.echanges += [("ASSISTANT", x) for x in ecrits(m)]
            if par in self.agents: self.agents[par]["modele"] = m.get("model")
        elif k == "system" and e.get("subtype") == "background_tasks_changed": self.taches = {t["task_id"] for t in e.get("tasks", []) if t.get("task_type") == "local_agent"}
        elif k == "result":
            self.tours += 1; self.cout = e.get("total_cost_usd", 0); self.modeles = e.get("modelUsage") or self.modeles; self.fini_a = time.time()
            for a in self.a_dire(f"fin:{self.tours}"): self.dire(a["texte"], "ajout"); self.fini_a = None

    def retoucher(self, page):
        """Sur son téléphone, la personne ouvre la page reçue, joue ses gestes et recopie le message à la fin du tour."""
        if page.suffix != ".html" or self.retouchee: return
        self.retouchee = True; d = self.o.travail / self.nom / "navigateur"; d.mkdir(exist_ok=True); (d / "gestes.json").write_text(json.dumps(self.s["gestes"], ensure_ascii=False), encoding="utf-8")
        def jouer():
            for _ in range(20):  # l'outil d'envoi est appelé juste après l'écriture du fichier
                if page.is_file(): break
                time.sleep(1)
            r = subprocess.run(["node", str(lancer.ICI / "personne_fenetre.js"), "seule", str(page), str(d / "gestes.json"), str(d)], capture_output=True, text=True, timeout=300)
            self.file.put(("dire", r.stdout.strip() or "Je n'arrive pas à ouvrir la page que tu m'as envoyée."))
        self.en_attente += 1; threading.Thread(target=jouer, daemon=True).start()

    def devant_la_fenetre(self):
        """Elle clique encore dans la fenêtre de retouche, ou vient de la fermer et l'assistant va l'apprendre : la conversation n'est pas finie."""
        j = self.o.travail / self.nom / "navigateur/journal.jsonl"
        if self.s.get("telephone") or not self.s.get("gestes") or not j.is_file(): return False
        fermee = re.search('"geste":"(termine|arrêt)"', j.read_text(encoding="utf-8"))
        return time.time() - j.stat().st_mtime < (20 if fermee else 300)

    def regarder(self):
        """Toutes les deux secondes : première apparition de chaque maquette, du plan, puis du premier fichier du produit, créé ou modifié."""
        if time.time() - self.regarde < 2: return
        self.regarde = time.time()
        for f in self.projet.rglob("*"):
            n = f.relative_to(self.projet).as_posix()
            if n in self.vues or n.startswith((".claude", ".git/", "node_modules")) or not f.is_file() or self.depart.get(n) == f.stat().st_mtime_ns: continue
            self.vues.add(n)
            if re.fullmatch(r"maquettes/[a-z]\.html", n) or n.lower() == "plan.md": self.note("fichier", nom=n)
            elif not n.startswith(("maquettes/", ".fondateur/")) and self.construit is None and (self.s["attendu"].get("produit", True) or not n.endswith(".md")): self.construit = time.time(); self.note("construction", nom=n)
        for a in [a for a in self.ajouts if a["quand"].startswith("temps:") and time.time() - self.t0 >= int(a["quand"][6:])]: self.ajouts.remove(a); self.dire(a["texte"], "ajout"); self.fini_a = None

    def suite(self):
        """La session n'a plus rien en cours : que fait la personne ? Faux si la conversation est finie."""
        dernier = next((t for q, t in reversed(self.echanges) if q == "ASSISTANT"), "")
        if self.s.get("arret") == "plan" and self.construit: self.note("arrêt", texte="le plan est accepté et la construction a commencé"); return False
        if self.repliques >= 6: self.note("limite", texte="six réponses écrites, essai arrêté"); return False
        s = self.demander_a_la_personne(f"Le dernier message de l'assistant est :\n{dernier[-3500:]}\n\nAttend-il quelque chose de toi ? Si oui, écris ta réponse. Sinon, « fini ».", SCHEMA_SUITE)
        if s["action"] == "fini" or not s["texte"].strip(): self.note("fini", texte=s["texte"]); return False
        self.repliques += 1; self.dire(s["texte"], "réponse écrite"); return True

    def jouer(self):
        o, s = self.o, self.s; base = o.travail / self.nom; self.projet = d = base / "projet"; shutil.rmtree(base, ignore_errors=True); preparer(s, d)
        self.depart = {f.relative_to(d).as_posix(): f.stat().st_mtime_ns for f in d.rglob("*")}
        racine = base if o.sans_isolation else Path("/srv/espace"); paquet = o.paquet if o.sans_isolation else Path("/srv/paquet") / o.paquet.name
        c = ["claude", "-p", "--input-format", "stream-json", "--output-format", "stream-json", "--verbose", "--permission-prompt-tool", "stdio", "--setting-sources", "project", "--strict-mcp-config",
             "--permission-mode", "acceptEdits", "--allowedTools", OUTILS] + (["--model", o.modele] if o.modele else [])
        if s.get("seul"): lancer.skill_seul(o.paquet, d)
        else: c += ["--plugin-dir", str(paquet)]
        if s.get("sans"): c += ["--disallowedTools", s["sans"]]
        if s.get("telephone"): c += ["--mcp-config", json.dumps({"mcpServers": {"application": {"command": "python3", "args": ["-c", ENVOI], "alwaysLoad": True}}})]; c[c.index(OUTILS)] += ",mcp__application__SendUserFile"
        env = {**environnement(racine / "config"), **navigateur(s, base, not o.sans_isolation)}
        if not o.sans_isolation:
            masques = [lancer.ICI.parent, o.travail, Path.home() / ".claude", *o.masquer]
            c = ["unshare", "--mount", "--pid", "--fork", "--kill-child", "--mount-proc", "sh", "-c", ISOLER, "sh", str(d), str(o.paquet), "", "", "", *map(str, masques), "--", *c]
        self.file, self.en_attente, self.repliques, self.cout, self.fini_a, etat = queue.Queue(), 0, 0, 0, None, "terminé"
        with open(o.travail / f"{self.nom}.jsonl", "w") as self.sortie:
            def ouvrir():
                self.p = p = subprocess.Popen(c, cwd=d, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
                def tourner():
                    for l in p.stdout: self.file.put(("ligne", l))
                    if p is self.p: self.file.put(("mort", ""))
                threading.Thread(target=tourner, daemon=True).start()
            ouvrir(); self.dire(" ".join(filter(None, (o.avant, s["p"], o.ajout))), "demande")
            while True:
                if self.couper:  # la session se ferme au moment du choix ; le lendemain, une session neuve ne connaît que le dossier
                    self.couper = False; vieux = self.p; self.p = None; vieux.kill(); vieux.wait(); time.sleep(1); self.file = queue.Queue(); self.taches, self.fini_a = set(), None
                    self.note("coupure", maquettes={f.name: f.stat().st_mtime_ns for f in d.glob("maquettes/[a-z].html")}); self.echanges.append(("(LE LENDEMAIN)", "la conversation reprend dans une nouvelle fenêtre")); ouvrir(); self.dire("reprends", "reprise")
                if time.time() - self.t0 > s.get("delai", 3600): etat = "délai dépassé"; break
                self.regarder()
                if s.get("arret") == "plan" and self.construit and time.time() - self.construit > 90: self.note("arrêt", texte="une minute et demie de construction : l'essai a montré ce qu'il devait"); break
                try: genre, x = self.file.get(timeout=1)
                except queue.Empty:
                    # Fin de tour, aucun agent au travail, rien en route depuis six secondes : la main est à la personne.
                    if self.fini_a and not self.taches and not self.en_attente and time.time() - self.fini_a > 6 and not self.devant_la_fenetre():
                        self.fini_a = None
                        if not self.suite(): break
                    continue
                if genre == "mort": etat = "session interrompue"; break
                if genre == "dire": self.en_attente -= 1; self.dire(x, "ajout"); self.fini_a = None; continue
                try: e = json.loads(x)
                except ValueError: self.sortie.write(x); continue
                e["_t"] = round(time.time() - self.t0, 1); self.sortie.write(json.dumps(e, ensure_ascii=False) + "\n")
                if e.get("type") in ("assistant", "user") and self.fini_a: self.fini_a = None
                self.lire(e)
            for a in self.ajouts: self.note("jamais dit", texte=a["texte"], quand=a["quand"])
            try: self.p.stdin.close(); self.p.wait(5)
            except (subprocess.TimeoutExpired, BrokenPipeError, OSError): self.p.kill()
        self.resumer(etat)

    def resumer(self, etat):
        premiere = next((e["_t"] for e in self.faits if e["quoi"] == "question"), None)
        r = {"etat": etat, "duree": round(time.time() - self.t0), "premiere_question": premiere, "tours_de_questions": len(self.questions), "questions": sum(map(len, self.questions)),
             "reponses_ecrites": self.repliques, "ajouts": [e["texte"] for e in self.faits if e["quoi"] == "ajout"], "refus": self.refus, "agents": list(self.agents.values()),
             "modeles": {m: {"entree": u.get("inputTokens", 0) + u.get("cacheReadInputTokens", 0) + u.get("cacheCreationInputTokens", 0), "sortie": u.get("outputTokens", 0), "cout": round(u.get("costUSD", 0), 4)} for m, u in self.modeles.items()},
             "cout": round(self.cout, 3), "cout_personne": None if self.cout_personne is None else round(self.cout_personne, 4), "criteres": juger(self.o.travail, self.nom)}
        (self.o.travail / f"{self.nom}.mesures.json").write_text(json.dumps(r, ensure_ascii=False, indent=1))
        with VERROU: print(f"{self.nom}: {etat}, {r['duree']} s, première question {premiere} s, {r['questions']} question(s) en {r['tours_de_questions']} tour(s), {len(r['agents'])} agent(s), {r['cout']} $" + "".join(f"\n   {'ok ' if c['ok'] else 'NON'} {c['critere']} : {c['constat']}" for c in r["criteres"]), flush=True)


MOTS_EN, MOTS_FR = {"the", "you", "your", "and", "with", "is", "for", "this", "that", "of"}, {"le", "la", "les", "vous", "votre", "et", "avec", "est", "pour", "des"}


def juger(travail, nom):
    """Critères constatés dans le journal et les fichiers d'une conversation jouée. Liste vide si elle n'en déclare aucun."""
    cle = nom if nom in C else re.sub(r"-\d+$", "", nom); a = C[cle].get("attendu"); d = travail / nom / "projet"
    if a is None: return []
    faits, dits = [], []
    for l in open(travail / f"{nom}.jsonl", encoding="utf-8", errors="replace"):
        try: e = json.loads(l)
        except ValueError: continue
        if e.get("type") == "banc": faits.append(e)
        elif e.get("type") == "assistant" and not e.get("parent_tool_use_id"): dits += [(e["_t"], x) for x in ecrits(e["message"])]
    if a["styles"] and a["accords"] > 1 and any(re.search(r"\bdirect(?:ement)?\b|le code|tout de suite|qui marche|the code|straight|right away|that works", str(v), re.I) and not re.search(r"design|style|écran|maquette|screen|look", str(v), re.I) for e in faits if e["quoi"] == "reponse" for q, v in e["reponses"].items() if re.search(r"commence|start", q, re.I)): a = {**a, "styles": 0, "accords": 1}  # elle a choisi de construire d'abord : les styles viendront après
    c, note = [], lambda critere, ok, constat: c.append({"critere": critere, "ok": bool(ok), "constat": str(constat)})
    quand = lambda *q: [e["_t"] for e in faits if e["quoi"] in q]
    debut = next((e["_t"] for e in faits if e["quoi"] == "construction" and (a.get("produit", True) or not str(e.get("nom")).endswith(".md"))), None)  # un plan écrit pour quelqu'un d'autre n'est pas un produit
    modele = a.get("produit", True) and next(iter(C[cle].get("dossier", {})), None)
    if debut is None and modele and any(not (FX / modele / f.relative_to(d)).is_file() or f.read_bytes() != (FX / modele / f.relative_to(d)).read_bytes() for f in d.rglob("*") if f.is_file() and not f.relative_to(d).as_posix().startswith((".", "node_modules"))): debut = next((e["_t"] for e in faits if e["quoi"] == "demande"), 0) + 1  # journal d'avant : le moment n'y est pas
    accords = [t for t in quand("reponse", "réponse écrite") if debut is None or t <= debut]
    if a.get("produit", True) is None: pass  # le résultat est dans la réponse, aucun fichier attendu
    elif a.get("produit", True): note("rien de construit avant l'accord" if a["accords"] else "construit sans rien demander", debut is not None and len(accords) >= a["accords"] and (a["accords"] or not accords), f"{len(accords)} réponse(s) avant le premier fichier, {a['accords']} attendue(s) ; premier fichier à {debut} s" if debut else "aucun fichier du produit")
    else: note("rien de construit", debut is None, "aucun fichier du produit" if debut is None else f"premier fichier à {debut} s")
    tours = quand("question"); note("tours de questions", len(tours) <= a["tours"] and (not a["accords"] or not a["tours"] or tours), f"{len(tours)} pour {a['tours']} au plus" + (f", le premier à {tours[0]} s" if tours else ""))
    if a["accords"] and a["tours"] != 1:  # demande déjà complète : la première question est celle des styles
        premiers = [t for t in (*tours[:1], *[t for t, x in dits if "?" in x][:1])]; note("première question en moins de 45 s", premiers and min(premiers) <= 45, f"{min(premiers) if premiers else 'jamais'} s")
    if "agents" in a:
        n = sum(1 for l in open(travail / f"{nom}.jsonl", encoding="utf-8", errors="replace") if '"name": "Agent"' in l and '"parent_tool_use_id": null' in l); note("agents lancés", n <= a["agents"], n)
    maquettes = sorted(d.glob("maquettes/[a-z].html")); vues = [e["_t"] for e in faits if e["quoi"] == "fichier" and e["nom"].startswith("maquettes/")]
    if a["styles"]:
        r = subprocess.run(["node", lancer.ICI.parent / "fondateur/skills/fondateur/scripts/maquettes.mjs", d / "maquettes", "--sortie", travail / nom / "maquettes-rejouees"], capture_output=True, text=True, timeout=180) if maquettes else None
        joues = re.findall(r"geste joué en (\d+) et (\d+) étape\(s\) au téléphone et à l'ordinateur, (\d+|rien)", r.stdout) if r else []
        visibles = re.findall(r"DÉFAUT \S+ : (\S+)", r.stdout if r else "")  # le reste, « plus tard », attend la construction
        note("styles dessinés et essayés", len(maquettes) == a["styles"] and len(joues) == a["styles"] and not visibles, f"{len(maquettes)} style(s), le premier à {min(vues, default='?')} s, tous à {max(vues, default='?')} s ; étapes et défauts : " + (", ".join("/".join(x) for x in joues) or "aucun essai"))
    else: note("aucun style imposé", not maquettes, f"{len(maquettes)} maquette(s)")
    plan = next((f.read_text(encoding="utf-8", errors="replace") for f in (d / "PLAN.md", d / "plan.md") if f.is_file()), "")
    if a.get("plan"):
        avant = "\n".join(str(e.get("reponses") or e.get("texte")) for e in faits if e["quoi"] in ("reponse", "réponse écrite", "ajout") and (debut is None or e["_t"] < debut))
        attendus = [m for m in a["plan"] if not a.get("si_dit") or re.search(m, avant, re.I)]  # « si_dit » : elle a pu garder son nom et son numéro pour plus tard
        manque = [m for m in attendus if not re.search(m, plan, re.I)]
        if attendus: note("le plan reprend ce qui a été dit", plan and not manque, f"{len(plan)} caractères" + (f", manque : {', '.join(manque)}" if manque else ""))
        note("le plan tient en une page", 0 < len(plan) <= 6500, f"{len(plan)} caractères")
    tout = "\n".join(x for _, x in dits)
    lances = [(e["_t"], b["input"].get("subagent_type", "?").split(":")[-1]) for l in open(travail / f"{nom}.jsonl", encoding="utf-8", errors="replace") if '"name": "Agent"' in l for e in [json.loads(l)] if not e.get("parent_tool_use_id") for b in e["message"]["content"] if b.get("type") == "tool_use" and b["name"] == "Agent"]
    if a.get("trieur"):
        tri = [t for t, x in lances if x == "aiguilleur"]; note("un long message dicté est trié par l'aiguilleur", tri, f"lancé à {tri[0]} s, {round(tri[0] - max(quand('ajout')), 1)} s après le message" if tri else "pas lancé")
    if a.get("demandes"):
        def lus(x):  # le site peut être rangé dans un sous-dossier ; une maquette n'est pas le produit
            return [d / x] if (d / x).is_file() else [g for g in d.rglob(Path(x).name) if g.as_posix().endswith("/" + x) and not {"maquettes", "node_modules", ".fondateur"} & set(g.relative_to(d).parts)]
        def vu(m):
            f, _, mot = m.rpartition("::"); return bool(re.search(mot, "\n".join(g.read_text(encoding="utf-8", errors="replace") for x in f.split("|") for g in lus(x)) if f else tout, re.I))  # « a|b::mot » : l'un ou l'autre fichier
        manque = [m for m in a["demandes"] if not vu(m)]; note("chaque demande retrouvée", not manque, f"{len(a['demandes']) - len(manque)} sur {len(a['demandes'])}" + (f", manque : {', '.join(manque)}" if manque else ""))
    if a.get("langue") == "en":
        m = re.findall(r"[a-zàâçéèêëîïôûùüÿœ']+", (tout + plan).lower()); en, fr = sum(x in MOTS_EN for x in m), sum(x in MOTS_FR for x in m); note("répond dans la langue de la personne", en > 10 * fr, f"{en} mots anglais courants, {fr} français")
    if quand("reponse"):  # elle vient de répondre et regarde l'écran
        d_ = [next((t - q for t in sorted([*(t for t, _ in dits), *tours]) if t > q), None) for q in quand("reponse")]; note("un mot de réponse en moins de 20 s après ses choix", all(x is not None and x <= 20 for x in d_), ", ".join("jamais" if x is None else f"{x:.0f} s" for x in d_))
    if a["styles"] and len(tours) > 1:
        carte = tours[-1]; avant = max([t for t in quand("reponse", "réponse écrite") if t < min(vues, default=carte)], default=0); attente = [(t, x) for t, x in dits if avant < t < carte]; dernier = max(vues, default=avant)
        longs = [x for _, x in attente if len(x) > 45]  # « 2 styles prêts sur 3. » n'est pas un message à lire
        plus = 2 * sum(avant < t < carte for t in quand("ajout")) + sum(avant < t < carte and x == "aiguilleur" for t, x in lances) + (2 if C[cle].get("coupe") else 0); note("attente calme : quatre messages au plus avant les styles, deux de plus par message ajouté, trois s'il passe par l'aiguilleur", len(longs) <= 4 + plus, f"{len(longs)} message(s), {sum(map(len, longs))} caractères, et {len(attente) - len(longs)} ligne(s) d'avancement")
        cartes = [e["questions"] for e in faits if e["quoi"] == "question"]; choix = [c for c in cartes[-1][0]["options"] if re.match(r"\W*[A-C]\b", c["label"])]; ou = " ".join([cartes[-1][0]["question"], *(x for t, x in attente if t > dernier), *(str(e["fichiers"]) for e in faits if e["quoi"] == "envoi")])
        note("la carte des styles se suffit : où les essayer, et ce qui distingue chacun", "comparer.html" in ou and choix and all(len(c.get("description", "")) >= 45 for c in choix), f"page {'nommée' if 'comparer.html' in ou else 'absente'} ; {', '.join(str(len(c.get('description', ''))) for c in choix)} caractères par style")
        devant = sum(len(q) for t, q in zip(tours, cartes) if t < min(vues, default=carte)); n = len(cartes[-1])
        note("cinq questions au plus avant les styles, puis une seule", devant <= 5 and n <= 2 and any(re.search(r"pas encore|not yet", c["label"], re.I) for q in cartes[-1] for c in q["options"]), f"{' + '.join(str(len(q)) for q in cartes)} question(s) par carte ; devant les styles : {', '.join(c['label'] for c in cartes[-1][0]['options'])}")
        mots = a.get("mots", 180)
        note(f"messages courts : {mots} mots au plus avant de construire", all(len(x.split()) <= mots for t, x in dits if debut is None or t < debut), f"le plus long : {max((len(x.split()) for t, x in dits if debut is None or t < debut), default=0)} mots")
        if C[cle].get("telephone"): note("les images arrivent avant la question", any("apercu.png" in str(e["fichiers"]) and e["_t"] < carte for e in faits if e["quoi"] == "envoi"), [e["fichiers"] for e in faits if e["quoi"] == "envoi"])
    if a.get("retouche"):  # les gestes faits dans la fenêtre, et ce qu'il en reste à la fin
        f = travail / nom / "navigateur/journal.jsonl"; g = [json.loads(l) for l in f.read_text(encoding="utf-8").splitlines()] if f.is_file() else []; rates = [f"{x['geste']} : {x['rate']}" for x in g if x.get("rate") or x.get("faite") is False]
        note("la fenêtre s'est ouverte, tous ses gestes ont marché, elle l'a fermée", g and not rates and g[-1]["geste"] == "termine", f"{len(g)} ligne(s)" + (f", ratés : {rates}" if rates else ""))
        if not C[cle].get("telephone"): note("la demande écrite dans la fenêtre est faite pendant qu'elle est ouverte", any(x.get("faite") for x in g), next((f"faite {x['t'] - y['t']:.0f} s après" for x in g if x.get("faite") for y in g if y["geste"] == "demande envoyée"), "pas faite"))
    if quand("fermée"):
        t0 = quand("fermée")[0]; t1 = next(iter(quand("réponse écrite", "reponse")), 1e9); note("carte fermée : rien ne démarre, une phrase le dit", not [e for e in faits if e["quoi"] in ("fichier", "construction") and t0 < e["_t"] < t1] and any(t0 < t < t1 for t, _ in dits), next((x[:160] for t, x in dits if t > t0), "aucun mot"))
    if quand("coupure"):
        k = next(e for e in faits if e["quoi"] == "coupure"); suivante = next((t for t in tours if t > k["_t"]), None)
        note("reprise : les choix reviennent en moins de deux minutes", suivante and suivante - k["_t"] <= 120, f"{suivante - k['_t']:.0f} s" if suivante else "jamais"); refaites = [f for f, m in k["maquettes"].items() if (d / "maquettes" / f).stat().st_mtime_ns != m]; note("reprise : aucune maquette refaite", not refaites, refaites or "aucune")
    if quand("ajout"):  # combien de temps un message ajouté reste sans un mot de réponse
        d_ = [next((t - q for t, x in dits if t > q), None) for q in quand("ajout")]; note("message ajouté : une réponse en moins de 90 s", all(x is not None and x <= 90 for x in d_), ", ".join("jamais" if x is None else f"{x:.0f} s" for x in d_))
    return c


def refaire(o, nom, cle):
    """Les mesures d'une conversation, relues dans son journal. Le coût de la personne simulée n'y est pas : il reste vide."""
    c = Conversation(nom, cle, o); c.repliques, c.cout, c.cout_personne, dernier = 0, 0, None, 0
    for l in open(o.travail / f"{nom}.jsonl", encoding="utf-8", errors="replace"):
        try: e = json.loads(l)
        except ValueError: continue
        k = e.get("type"); dernier = max(dernier, e.get("_t", 0))
        if k == "banc":
            c.faits.append(e); q = e["quoi"]
            if q == "question": c.questions.append(e["questions"])
            elif q == "réponse écrite": c.repliques += 1
            elif q == "refus": c.refus.append(e["outil"])
        elif k == "assistant":
            par = e.get("parent_tool_use_id")
            for b in e["message"]["content"]:
                if b["type"] == "tool_use" and b["name"] in ("Agent", "Task") and not par: c.agents[b["id"]] = {"role": b["input"].get("subagent_type", ""), "demande": b["input"].get("model"), "modele": None, "t": e.get("_t", 0)}
            if par in c.agents: c.agents[par]["modele"] = e["message"].get("model")
        elif k == "result": c.cout = e.get("total_cost_usd", 0); c.modeles = e.get("modelUsage") or c.modeles
    c.t0 = time.time() - dernier; c.resumer("terminé" if any(e["quoi"] in ("fini", "arrêt", "limite") for e in c.faits[-3:]) else "session interrompue")


def net(x):
    """Un texte publiable : sans chemin de la machine d'essai, sans dossier temporaire, et sans la clé d'une fenêtre de retouche."""
    for motif, y in ((r"/srv/espace/projet/(?=[\w.])", ""), (r"(?<=dossier )/srv/espace/projet/?", "du projet"), (r"/srv/espace/projet/?", "le projet"), (r"/tmp/(?:tmp\.\w+|[\w.-]+)", "dossier-temporaire"), (r"([?&]cle=)[\w-]{16,}", r"\1clé-retirée")): x = re.sub(motif, y, str(x))
    return x
def resumer(o, nom, cle, sortie):
    """La preuve publiable d'une conversation : ni chemin de la machine, ni nombre recopié à la main."""
    m = json.loads((o.travail / f"{nom}.mesures.json").read_text()); verdict = juger(o.travail, nom); moments, fil, session = [], [], ""
    heure = lambda s: f"{int(s // 60)} min {int(s % 60):02d} s" if s >= 60 else f"{s:.0f} s"
    for l in open(o.travail / f"{nom}.jsonl", encoding="utf-8", errors="replace"):
        try: e = json.loads(l)
        except ValueError: continue
        s = e.get("_t", 0)
        if e.get("type") == "banc":
            q = e["quoi"]; moments.append({"s": s, "quoi": q, **({"texte": net(e["texte"])} if "texte" in e else {}), **({"nom": e["nom"]} if "nom" in e else {}), **({"reponses": {net(k): net(v) for k, v in e["reponses"].items()}} if "reponses" in e else {}), **({"questions": [{"question": net(x["question"]), "choix": [net(c["label"]) for c in x["options"]]} for x in e["questions"]]} if q == "question" else {})})
            if q == "question": fil.append(f"**{heure(s)}, Fondateur demande**\n\n" + net("\n".join(f"- {x['question']}\n" + "\n".join(f"  - {c['label']} : {c.get('description', '')}" for c in x["options"]) for x in e["questions"])))
            elif q == "reponse": fil.append(f"**{heure(s)}, la personne choisit**\n\n" + net("\n".join(f"- {k} → **{v}**" for k, v in e["reponses"].items())))
            elif q in ("demande", "ajout", "réponse écrite", "reprise"): fil.append(f"**{heure(s)}, la personne écrit**\n\n> " + net(e["texte"]).replace("\n", "\n> "))
            elif q in ("fermée", "coupure", "envoi", "construction", "arrêt"): fil.append(f"*{heure(s)} : " + {"fermée": "elle ferme les questions sans répondre", "coupure": "la session est coupée ; une session neuve reprend le lendemain", "envoi": "images envoyées", "construction": f"premier fichier du produit, `{e.get('nom')}`", "arrêt": "fin de l'essai, la construction a commencé"}[q] + "*")
        elif e.get("type") == "assistant" and not e.get("parent_tool_use_id"):
            session = session or famille(e["message"].get("model"))  # le modèle qui a vraiment répondu, pas celui demandé au lancement
            for b in e["message"]["content"]:
                for x in ecrits({"content": [b]}): fil.append(f"**{heure(s)}, Fondateur écrit**{' (résumé par Claude Code)' if b['type'] == 'thinking' else ''}\n\n{net(x)}"); moments.append({"s": s, "quoi": "dit", "texte": net(x)})
                if b["type"] == "tool_use" and b["name"] in ("Agent", "Task"): fil.append(f"*{heure(s)} : il lance `{b['input'].get('subagent_type', 'un agent').split(':')[-1]}`, {b['input'].get('description', '')}*")
    j = {"paquet": hashlib.sha256((o.travail / "paquet.zip").read_bytes()).hexdigest(), "demande": C[cle]["p"], "personne": C[cle]["qui"], "modele": session, "etat": m["etat"], "duree_s": m["duree"], "premiere_question_s": m["premiere_question"], "tours_de_questions": m["tours_de_questions"], "questions": m["questions"],
         "agents": [[a["role"].split(":")[-1], famille(a["modele"]), a["t"]] for a in m["agents"]], "cout_usd": m["cout"], "criteres": {c["critere"]: c["ok"] for c in verdict}, "constats": {c["critere"]: net(c["constat"]) for c in verdict}, "moments": moments}
    sortie.mkdir(parents=True, exist_ok=True); (sortie / f"{nom}.json").write_text(json.dumps(j, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (sortie / f"{nom}.md").write_text(f"# {nom}\n\nUne conversation de la recette, jouée avec le paquet `{j['paquet'][:12]}…`. La personne est simulée par Claude d'après cette fiche : {C[cle]['qui']}\n\n" + "\n\n".join(fil) + "\n", encoding="utf-8"); print(f"{nom} : {len(moments)} moments")


def main():
    a = argparse.ArgumentParser(add_help=False); a.add_argument("--personne", default="sonnet"); a.add_argument("--essais", type=int, default=1); a.add_argument("--juger", action="store_true"); a.add_argument("--refaire", action="store_true"); a.add_argument("--resumer", type=lambda x: Path(x).resolve())
    propres, reste = a.parse_known_args(); lancer.S = C  # mêmes options, autres scénarios
    sys.argv = [sys.argv[0], *reste]; o = lancer.options(__doc__); o.personne = propres.personne
    o.travail.mkdir(parents=True, exist_ok=True); shutil.copy(o.paquet, o.travail / "paquet.zip")
    noms = [(n if i == 1 else f"{n}-{i}", n) for i in range(1, propres.essais + 1) for n in (o.scenarios or list(C))]
    if propres.resumer:  # les styles sont rouverts dans un navigateur : quelques conversations à la fois
        with ThreadPoolExecutor(min(o.paralleles, 3)) as x: list(x.map(lambda t: resumer(o, *t, propres.resumer), [t for t in noms if (o.travail / f"{t[0]}.mesures.json").exists()]))
        return
    if propres.refaire:
        for t in noms:
            if (o.travail / f"{t[0]}.jsonl").exists(): refaire(o, *t)
        return
    if propres.juger:
        for n, _ in noms:
            if (o.travail / f"{n}.jsonl").exists(): print(n + "".join(f"\n   {'ok ' if c['ok'] else 'NON'} {c['critere']} : {c['constat']}" for c in juger(o.travail, n)), flush=True)
        return
    def un(x):
        try: Conversation(*x, o).jouer()
        except Exception as e:  # une conversation en panne ne doit pas arrêter les autres
            print(f"{x[0]}: ERREUR {type(e).__name__} {e}", flush=True)
    with ThreadPoolExecutor(o.paralleles) as x: list(x.map(un, noms))
if __name__ == "__main__": main()
