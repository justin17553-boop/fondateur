#!/usr/bin/env python3
"""Reconstruit la comptabilité d'un mois depuis les originaux. Brouillon, à valider par une personne.

  python3 outils/compta_atelier.py --mois 2026-11

Lit pieces/, releve-*.csv et comptabilite/decisions.csv. Le premier mois s'écrit dans comptabilite/,
les suivants dans comptabilite/AAAA-MM/. N'écrit jamais dans les originaux ni dans a-valider.md.
Codes : 0 fait ; 1 fait, mais au moins un original n'a pas pu être compté ; 2 arrêt, rien d'écrit.
"""
import argparse
import hashlib
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True

import calcul                                                             # noqa: E402
import tableau_de_bord                                                    # noqa: E402
from lecture import Blocage, empreinte, lire_decisions, lire_pieces, lire_releves, simple, txt, IGNORES  # noqa: E402

FEC = ("JournalCode JournalLib EcritureNum EcritureDate CompteNum CompteLib CompAuxNum CompAuxLib PieceRef PieceDate EcritureLib "
       "Debit Credit EcritureLet DateLet ValidDate Montantdevise Idevise").split()
JOURNAUX = {"VE": "Ventes", "AC": "Achats", "BQ": "Banque", "OD": "Opérations diverses"}


def sans_formule(texte):
    """Un texte de pièce ne doit pas devenir une formule à l'ouverture dans un tableur."""
    if texte[:1] in ("=", "+", "-", "@") and not re.fullmatch(r"-?\d+,\d\d", texte):
        return "'" + texte
    return texte


def csv_texte(colonnes, lignes):
    def case(v):
        return "" if v is None else sans_formule(re.sub(r"[;\r\n\t]+", " ", str(v)))
    return "".join(";".join(case(x) for x in l) + "\n" for l in [colonnes, *lignes])


def montant(v):
    return None if v is None else txt(v)


def fichiers_du_mois(m, plan, dates):
    """Le texte de chaque fichier produit (sauf le tableau de bord)."""
    r = {}
    r["pieces.csv"] = csv_texte("piece fichier date tiers sens ht tva ttc statut remarque".split(), [
        [p["piece"], p["fichier"], p["date"], p["tiers"], p["sens"], montant(p["ht"]), montant(p["tva"]), montant(p["ttc"]),
         p["statut"], p["remarque"]] for p in m.pieces])
    r["journal.csv"] = csv_texte("date journal ecriture piece compte libelle debit credit fichier ligne".split(), [
        [l["date"], l["journal"], l["ecriture"], l["piece"], l["compte"], l["libelle"], montant(l["debit"] or None),
         montant(l["credit"] or None), l["fichier"], l["ligne"]] for l in m.journal])
    r["rapprochement.csv"] = csv_texte("date libelle montant piece statut remarque fichier ligne".split(), [
        [b["date"], b["libelle"], txt(b["montant"]), b["piece"], b["statut"], b["remarque"], m.releve.fichier, b["ligne"]]
        for b in m.banque])
    comptes = sorted({l["compte"] for l in m.journal}, key=lambda c: (c[:3], int(c)))
    r["comptes.csv"] = csv_texte(["compte", "libelle"], [[c, plan.get(c, "")] for c in comptes])
    fec = ["\t".join(FEC)]
    for l in m.journal:
        d = f"{l['date']:%Y%m%d}"
        premiere = l["piece"].split(" + ")[0]
        date_piece = f"{dates[premiere]:%Y%m%d}" if premiere in dates else d
        v = [l["journal"], JOURNAUX[l["journal"]], l["ecriture"], d, l["compte"], plan.get(l["compte"], ""), "", "", l["piece"],
             date_piece, l["libelle"], txt(l["debit"]), txt(l["credit"]), "", "", "", "", ""]
        fec.append("\t".join(sans_formule(re.sub(r"[\t\r\n]+", " ", x)) for x in v))
    r["export-comptable.txt"] = "\n".join(fec) + "\n"
    return r


def dossier_du_mois(racine, cle, premier):
    return racine / "comptabilite" if cle == premier else racine / "comptabilite" / cle


def lire_publies(racine, premier, cible):
    """Les fichiers et statuts des pieces.csv déjà produits, jusqu'au mois demandé."""
    publies, cle = {}, premier
    while premier and cle <= cible:
        chemin = dossier_du_mois(racine, cle, premier) / "pieces.csv"
        if chemin.is_file():
            lignes = [l.split(";") for l in chemin.read_text(encoding="utf-8", errors="replace").splitlines()[1:]]
            publies[cle] = {l[1]: l[8] for l in lignes if len(l) > 8}
        cle = calcul.suivant(cle)
    return publies


def signaler_tardives(m, resultats, publies):
    """Un fichier arrivé après la production de son mois est nommé dans le mois demandé, jamais passé sous silence."""
    connus = {f for cle, fichiers in publies.items() if cle < m.cle for f in fichiers}
    montres = {r["fichier"] for r in m.pieces}
    for cle in sorted(resultats):
        if cle not in publies:
            continue
        for r in resultats[cle][0].pieces:
            f = r["fichier"]
            if f in connus or f in montres or r["statut"] == "à vérifier":
                continue
            montres.add(f)
            quoi = "double d'une pièce déjà comptée" if r["statut"] == "doublon" else "non comptée"
            remarque = f"Arrivée après la production {calcul.de_mois(cle)} : {quoi}"
            m.pieces.append({**r, "statut": "doublon" if r["statut"] == "doublon" else "hors période", "remarque": remarque})
            m.fichiers = sorted({*m.fichiers, f})
            geste = "Ne pas la payer deux fois." if r["statut"] == "doublon" else \
                f"Si elle doit entrer dans les comptes : rattacher;{f};{m.cle};motif dans decisions.csv."
            m.points.append((1, f"Fichier arrivé en retard : {f}", remarque + ".", geste, r["ttc"]))
            m.avertissements.append(f"{f} : {remarque.lower()}. {geste}")
    m.points.sort(key=lambda x: x[0])


def signaler_le_reste(m, racine, pieces, releves, decisions):
    """Ce que les comptes du mois ne prennent pas est nommé."""
    for p in m.futures:
        texte = f"{p.fichier} est datée du {p.date:%d/%m/%Y}, après {calcul.nom_mois(m.cle)} : non comptée ce mois-ci."
        m.avertissements.append(texte)
        if calcul.mois_de(p.date) not in releves:
            m.points.append((2, f"Pièce d'un mois sans relevé : {p.fichier}", texte, "Vérifier la date et l'année de la facture.", p.ttc))
    for f in sorted(racine.iterdir()):
        if f.name.startswith(".") or f.name in IGNORES or f.name == "__pycache__":
            continue
        if f.is_dir() and f.name not in ("pieces", "comptabilite", "outils"):
            texte = f"Le dossier {f.name}/ à la racine n'est pas lu."
        elif f.is_file() and f.name != "A-LIRE.md" and not (f.name.upper().startswith("REL") and f.suffix.lower() == ".csv"):
            texte = f"{f.name} à la racine n'est pas lu."
        else:
            continue
        geste = "Une facture va dans pieces/ventes ou pieces/achats ; un relevé s'appelle releve-….csv."
        m.avertissements.append(f"{texte} {geste}")
        m.points.append((1, texte, "Rien de ce qu'il contient n'est compté.", geste, None))
    visibles = {x for p in pieces for x in (simple(p.fichier), simple(p.fichier.rsplit("/", 1)[-1]))}
    libelles = {simple(x[1]) for r in releves.values() for x in r.mouvements}
    for regle, connus in (("rattacher", visibles), ("statut_fichier", visibles), ("rapprocher", libelles), ("justifie", libelles)):
        for k, (cle, _) in decisions.regles[regle].items():
            if k not in connus:
                m.avertissements.append(f"decisions.csv : « {regle};{cle} » ne vise aucun {'mouvement' if regle in ('rapprocher', 'justifie') else 'fichier'}, "
                                        "la ligne est sans effet. Vérifiez l'orthographe.")
    m.points.sort(key=lambda x: x[0])


def construire(racine, cible):
    """Calcule tout en mémoire. Renvoie (mois, dossier de sortie, fichiers, messages)."""
    decisions = lire_decisions(racine / "comptabilite" / "decisions.csv")
    pieces = lire_pieces(racine)
    releves = lire_releves(racine)
    premier = decisions.get("premier_mois", "mois")
    publies = lire_publies(racine, premier, cible)
    livre = calcul.Livre(pieces, releves, decisions, publies)
    plan = dict(calcul.PLAN)
    plan.update({cle: valeur for cle, valeur in decisions.regles["libelle_compte"].values()})
    messages, dates, resultats = [], {}, {}

    def retenir(m):
        calcul.controler(m)
        # l'état à la fin de ce mois, avant que les mois suivants ne le modifient
        m.ouverts_tous = [copie(s) for s in m.ouverts]
        m.plan = plan
        for s in livre.suivis:
            dates[s.numero] = s.p.date
        if m.cle == cible:
            signaler_le_reste(m, racine, pieces, releves, decisions)
            signaler_tardives(m, resultats, publies)
        resultats[m.cle] = (m, fichiers_du_mois(m, plan, dates))

    livre.jusqua(cible, retenir)

    # un mois déjà produit ne doit pas changer sans qu'on le dise
    for cle, (m, fichiers) in resultats.items():
        if cle == cible:
            continue
        dossier = dossier_du_mois(racine, cle, premier)
        differents = [f for f in ("journal.csv", "rapprochement.csv")
                      if (dossier / f).is_file() and (dossier / f).read_bytes() != fichiers[f].encode("utf-8")]
        if differents:
            nouveaux = [r["fichier"] for r in m.pieces if cle in publies and r["fichier"] not in publies[cle]]
            en_cause = f"    Fichier(s) arrivé(s) depuis : {', '.join(nouveaux)}\n" if nouveaux else ""
            raise Blocage(
                f"Les comptes {calcul.de_mois(cle, True)} déjà produits ({', '.join(differents)}) ne correspondent plus aux originaux : "
                "une pièce, le relevé ou une décision a changé depuis, ou un fichier a été retouché à la main.\n"
                f"{en_cause}"
                f"    Si ce mois n'est pas encore remis au comptable : relancez d'abord --mois {cle}.\n"
                "    Sinon, pour une facture arrivée en retard, ajoutez dans comptabilite/decisions.csv : "
                f"rattacher;{nouveaux[0] if nouveaux else 'pieces/.../nom-du-fichier.txt'};{cible};motif\n    puis relancez --mois {cible}.")
        if not (dossier / "journal.csv").is_file():
            messages.append(f"{calcul.nom_mois(cle).capitalize()} n'a pas encore été produit : lancez aussi --mois {cle}.")

    m, fichiers = resultats[cible]
    sortie = dossier_du_mois(racine, cible, premier)
    if m.journal and any(l["compte"] not in plan for l in m.journal):
        inconnus = sorted({l["compte"] for l in m.journal if l["compte"] not in plan})
        messages.append(f"Comptes sans nom : {', '.join(inconnus)}. Ajoutez libelle_compte;COMPTE;Nom;motif dans decisions.csv.")
    precedent = None
    avant = [c for c in resultats if c < cible]
    if avant:
        precedent = tableau_de_bord.chiffres(resultats[max(avant)][0])["tva"]
    fichiers["tableau-de-bord.html"] = tableau_de_bord.page(m, precedent, (sortie / "a-valider.md").is_file())
    fichiers["empreintes.txt"] = "".join(f"{empreinte(racine / f)}  {f}\n" for f in m.fichiers)

    return m, sortie, fichiers, messages


def copie(suivi):
    s = calcul.Suivi(suivi.p, suivi.numero, suivi.mois, suivi.comptee)
    s.regle, s.dernier, s.attente, s.bascule = suivi.regle, suivi.dernier, suivi.attente, suivi.bascule
    return s


def ecrire(sortie, fichiers):
    """Compare avant d'écraser. Une version remplacée est gardée dans anciennes-versions/."""
    messages = []
    sortie.mkdir(parents=True, exist_ok=True)
    for nom, texte in fichiers.items():
        chemin, neuf = sortie / nom, texte.encode("utf-8")
        if chemin.is_file():
            ancien = chemin.read_bytes()
            if ancien == neuf:
                continue
            if nom == "empreintes.txt":
                a = dict(reversed(l.split("  ", 1)) for l in ancien.decode("utf-8", "replace").splitlines() if "  " in l)
                b = dict(reversed(l.split("  ", 1)) for l in texte.splitlines())
                if a == b:
                    continue                                        # même contenu, autre ordre
                for f in sorted(set(a) - set(b)):
                    if not (sortie / f).exists() and not any((d / f).exists() for d in sortie.parents[:2]):
                        messages.append(f"ATTENTION : l'original {f}, utilisé la dernière fois, a disparu.")
                for f in sorted(set(a) & set(b)):
                    if a[f] != b[f]:
                        messages.append(f"ATTENTION : l'original {f} a changé depuis la dernière production.")
            garde = sortie / "anciennes-versions" / f"{chemin.stem}-{hashlib.sha256(ancien).hexdigest()[:8]}{chemin.suffix}"
            garde.parent.mkdir(exist_ok=True)
            garde.write_bytes(ancien)
            avant, apres = ancien.decode("utf-8", "replace").splitlines(), texte.splitlines()
            moins, plus = [l for l in avant if l not in set(apres)], [l for l in apres if l not in set(avant)]
            detail = f"{len(moins)} ligne(s) retirée(s), {len(plus)} ajoutée(s)" if moins or plus else "mêmes lignes, autre ordre"
            messages.append(f"MODIFIÉ {chemin.name} : {detail}. Ancienne version : {garde.relative_to(sortie)}")
        temporaire = chemin.with_name(chemin.name + ".tmp")
        temporaire.write_bytes(neuf)
        temporaire.replace(chemin)
    return messages


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--mois", required=True, help="le mois à reconstruire, par exemple 2026-11")
    a.add_argument("--dossier", type=Path, default=Path(__file__).resolve().parent.parent, help="dossier de l'atelier")
    o = a.parse_args(argv)
    for flux in (sys.stdout, sys.stderr):
        if hasattr(flux, "reconfigure"):
            flux.reconfigure(errors="replace")
    ecriture = False
    try:
        if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", o.mois):
            raise Blocage("Le mois s'écrit AAAA-MM, par exemple --mois 2026-11.")
        racine = o.dossier.resolve()
        originaux = [*racine.glob("*.csv"), *(racine / "pieces").rglob("*")]
        avant = {f: empreinte(f) for f in originaux if f.is_file()}
        m, sortie, fichiers, messages = construire(racine, o.mois)
        ecriture = True
        messages += ecrire(sortie, fichiers)
        if any(empreinte(f) != h for f, h in avant.items()):
            messages.append("ATTENTION : un original a changé pendant le traitement. Relancez.")
    except (Blocage, OSError) as e:
        print(f"ARRÊT : rien n'a été écrit pour {o.mois}." if isinstance(e, Blocage) else f"ARRÊT : {e}")
        for x in getattr(e, "messages", []):
            print(f"- {x}")
        return 2
    except Exception as e:                                  # défaut du programme : le dire clairement
        ou = e.__traceback__
        while ou.tb_next:
            ou = ou.tb_next
        print("ARRÊT : erreur imprévue du programme, " + (f"les fichiers de {o.mois} sont peut-être incomplets."
              if ecriture else f"rien n'a été écrit pour {o.mois}."))
        print(f"- {type(e).__name__} : {e} ({Path(ou.tb_frame.f_code.co_filename).name}, ligne {ou.tb_lineno}). "
              "Retirez la dernière pièce ajoutée pour l'isoler et signalez ce message.")
        return 2

    print(f"BROUILLON {calcul.nom_mois(o.mois)}, à valider avant toute déclaration.")
    etats = [p["statut"] for p in m.pieces]
    print("Pièces : " + ", ".join(f"{etats.count(s)} {s}" for s in ("retenue", "doublon", "hors période", "à vérifier") if s in etats))
    debit = sum(l["debit"] for l in m.journal)
    print(f"Journal : {len({l['ecriture'] for l in m.journal})} écritures, {len(m.journal)} lignes, débit = crédit = {txt(debit)}")
    print(f"Banque : {txt(m.releve.debut)} + mouvements = {txt(m.releve.fin)}, {len(m.banque)} mouvements")
    tva = tableau_de_bord.chiffres(m)["tva"]
    print(f"TVA du mois : {'crédit' if tva < 0 else 'à payer'} {txt(abs(tva))}")
    print(f"Points à régler : {len(m.points)} (voir le tableau de bord)")
    for x in messages + m.avertissements:
        print(f"- {x}")
    for x in m.non_classes:
        print(f"NON COMPTÉ : {x}")
    print(f"Écrit dans : {sortie.relative_to(racine)}/ (ouvrir tableau-de-bord.html)")
    return 1 if m.non_classes else 0


if __name__ == "__main__":
    sys.exit(main())
