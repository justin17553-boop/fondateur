"""Page HTML autonome du mois, calculée à partir des mêmes lignes que les fichiers CSV."""
import datetime
from html import escape

from calcul import PLAN, de_mois, eur, fin_de_mois, nom_mois, suivant
from lecture import txt

# dernier jour habituel de dépôt, quand il n'est pas le 24 (calendrier lu au lot 1, à confirmer)
FIN_DEPOT = {"2027-01": 25}

CSS = """
:root{color-scheme:light dark;--fond:#f9f9f9;--carte:#fff;--encre:#191919;--second:#5c5c5c;--trait:#e2e2e2;
--barre:#257de0;--alerte:#b3261e;--alerte-fond:#fdecea;--lien:#1757ac}
@media (prefers-color-scheme:dark){:root{--fond:#0b0b0b;--carte:#191919;--encre:#efefef;--second:#ababab;--trait:#333;
--barre:#338ced;--alerte:#ff8a80;--alerte-fond:#2b1614;--lien:#84b9f3}}
*{box-sizing:border-box}
body{margin:0;background:var(--fond);color:var(--encre);font:1rem/1.45 system-ui,-apple-system,"Segoe UI",sans-serif}
main,header{max-width:62rem;margin:0 auto;padding:0 1rem}
header{padding-top:1rem}
h1{font-size:1.5rem;margin:.2rem 0;text-wrap:balance}
h2{font-size:1.15rem;margin:1.8rem 0 .6rem}
a{color:var(--lien)}
p{margin:.4rem 0}
.second,small{color:var(--second);font-size:.875rem}
.brouillon{display:inline-block;border:1px solid var(--encre);border-radius:4px;padding:0 .5rem;font-weight:700;font-size:.8rem}
.urgent{background:var(--alerte-fond);border-left:5px solid var(--alerte);border-radius:6px;padding:.8rem 1rem;margin-top:1rem}
.urgent h2{margin:0 0 .3rem;color:var(--alerte)}
.tuiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,13rem),1fr));gap:.7rem}
.tuile,.bloc{background:var(--carte);border:1px solid var(--trait);border-radius:8px;padding:.8rem 1rem;min-width:0}
.tuile h3{font-size:.95rem;margin:0;font-weight:600}
.valeur{font-size:1.7rem;font-weight:600;white-space:nowrap;margin:.15rem 0}
.n{white-space:nowrap;font-variant-numeric:tabular-nums}
ul.liste{list-style:none;margin:0;padding:0}
ul.liste>li{display:flex;gap:.75rem;justify-content:space-between;align-items:baseline;padding:.55rem 0;border-top:1px solid var(--trait)}
ul.liste>li:first-child{border-top:0}
ul.liste>li>span:first-child{min-width:0;overflow-wrap:break-word}
ul.liste small{display:block}
.total{font-weight:700}
.piste{display:block;height:8px;margin-top:.3rem}
.barre{display:block;height:8px;background:var(--barre);border-radius:0 4px 4px 0;min-width:2px}
summary{cursor:pointer;padding:.5rem 0;font-weight:600}
footer{max-width:62rem;margin:2rem auto;padding:0 1rem}
@media print{details>*{display:block}}
"""


def n(montant):
    return f'<span class="n">{eur(montant)}</span>'


def liste(lignes, vide="Rien."):
    """lignes : (titre, détail, montant ou None, classe)."""
    if not lignes:
        return f'<p class="second">{escape(vide)}</p>'
    r = []
    for titre, detail, montant, classe in lignes:
        r.append(f'<li class="{classe}"><span>{escape(titre)}' + (f"<small>{escape(detail)}</small>" if detail else "")
                 + "</span>" + (n(montant) if montant is not None else "") + "</li>")
    return '<ul class="liste">' + "".join(r) + "</ul>"


def tuile(titre, montant, origine):
    return (f'<div class="tuile"><h3>{escape(titre)}</h3><p class="valeur">{eur(montant)}</p>'
            f"<small>{escape(origine)}</small></div>")


def solde(journal, *racines, sauf=()):
    """Débit moins crédit des comptes qui commencent par ces racines."""
    return sum(l["debit"] - l["credit"] for l in journal if l["compte"].startswith(racines) and l["journal"] not in sauf)


def chiffres(mois):
    j = mois.journal
    collectee, deductible = -solde(j, "44571"), solde(j, "44566")
    return {
        "ventes": -solde(j, "7"), "charges": solde(j, "6"),
        "charges_banque": sum(l["debit"] - l["credit"] for l in j if l["compte"].startswith("6") and l["journal"] == "BQ"),
        "collectee": collectee, "deductible": deductible, "tva": collectee - deductible,
        "attente_ventes": sum(s.attente - s.bascule for s in mois.ouverts_tous if s.p.sens == "vente"),
        "attente_achats": sum(s.attente - s.bascule for s in mois.ouverts_tous if s.p.sens == "achat"),
    }


def page(mois, precedent, a_valider):
    c = chiffres(mois)
    fin = fin_de_mois(mois.cle)
    depot = suivant(mois.cle)
    dernier = FIN_DEPOT.get(depot, 24)
    debut_depot, fin_depot = f"{depot}-15", f"{depot}-{dernier}"
    nom = nom_mois(mois.cle)
    tva = c["tva"]
    resultat_tva = ("Crédit de TVA" if tva < 0 else "TVA à payer")

    h = ['<!doctype html><html lang="fr"><head><meta charset="utf-8">',
         '<meta name="viewport" content="width=device-width,initial-scale=1">',
         f"<title>Atelier du Pignon : {escape(nom)} (brouillon)</title><style>{CSS}</style></head><body>",
         '<header><p><span class="brouillon">BROUILLON</span> <span class="second">à valider par une personne avant toute déclaration</span></p>',
         f"<h1>L’Atelier du Pignon : {escape(nom)}</h1>",
         "<p class=\"second\">Rien n’a été déclaré, payé ni envoyé. Ne remplace pas un expert-comptable.</p></header><main>"]

    # urgent
    h.append(f'<section class="urgent" aria-labelledby="urgent"><h2 id="urgent">Urgent : la TVA {escape(de_mois(mois.cle))}</h2>'
             f'<p><strong id="echeance" data-debut="{debut_depot}" data-fin="{fin_depot}">À déposer entre le 15 et le {dernier} '
             f'{escape(nom_mois(depot))}.</strong></p>'
             "<p>Vérifiez dans votre espace professionnel sur impots.gouv.fr si elle est déposée : le jour exact y est affiché (les dates ci-dessus sont les dates habituelles, à confirmer). "
             "Ce programme ne le sait pas. Si elle ne l’est pas, faites valider les chiffres et déposez sans attendre.</p>"
             f"<p>{resultat_tva} du mois, en brouillon : <strong>{n(abs(tva))}</strong></p></section>")

    # points
    h.append(f'<h2>À régler ({len(mois.points)})</h2><div class="bloc">')
    h.append(liste([(t, f"{e} À faire : {g}", m, "") for _, t, e, g, m in mois.points], "Aucun point à régler."))
    h.append("</div>")
    if a_valider:
        h.append('<p><a href="a-valider.md">a-valider.md</a> : les explications détaillées, les mentions de factures '
                 "à vérifier et les choix à faire valider.</p>")

    # l'essentiel
    h.append("<h2>L’essentiel du mois</h2><div class=\"tuiles\">")
    h.append(tuile("Ventes hors taxes", c["ventes"], "Journal : comptes 706 et 707, avoirs déduits."))
    detail = f"Journal : comptes en 6, dont {eur(c['charges_banque'])} vus seulement sur le relevé."
    h.append(tuile("Achats et frais hors taxes", c["charges"], detail))
    h.append(tuile("Résultat des pièces", c["ventes"] - c["charges"],
                   "Ventes moins achats et frais. Ce n’est PAS votre bénéfice : ni stock, ni cotisations, ni amortissements, "
                   "ni votre rémunération."))
    h.append(tuile("En banque", mois.releve.fin, f"Solde final du relevé {mois.releve.fichier}."))
    h.append("</div>")

    # TVA
    h.append('<h2>TVA</h2><div class="bloc">')
    lignes = [("TVA collectée, due pour ce mois", "Journal : compte 44571. Ventes encaissées, marchandises livrées.", c["collectee"], ""),
              ("TVA déductible sur les achats", "Journal : compte 44566.", c["deductible"], ""),
              (resultat_tva, "Collectée moins déductible.", abs(tva), "total"),
              ("TVA en attente sur vos ventes", "Compte 4458 : comptera le mois de l’encaissement. Pas dans le calcul ci-dessus.",
               c["attente_ventes"], "")]
    if c["attente_achats"]:
        lignes.append(("TVA en attente sur des achats de services", "Compte 4458 : déductible le mois du paiement.", c["attente_achats"], ""))
    if precedent is not None and precedent < 0:
        lignes.append(("Crédit du mois précédent (brouillon)", "À reporter seulement s’il a bien été déclaré : à confirmer. Non compté ci-dessus.",
                       -precedent, ""))
    h.append(liste(lignes) + "</div>")

    # à encaisser / à payer
    encaisser, payer, verifier = [], [], []
    for s in sorted(mois.ouverts_tous, key=lambda s: (s.p.date, s.numero)):
        p = s.p
        age = (fin - p.date).days
        tranche = "0 à 30 jours" if age <= 30 else "31 à 60 jours" if age <= 60 else "61 à 90 jours" if age <= 90 else "plus de 90 jours"
        ligne = (f"{s.numero} · {p.tiers}", f"Du {p.date:%d/%m/%Y}, {age} jours ({tranche}).", abs(s.reste), "")
        if not s.comptee:
            verifier.append((ligne[0], f"Du {p.date:%d/%m/%Y}, non comptée : aucun paiement vu, à vérifier.", abs(s.reste), ""))
        elif p.sens == "vente" and (s.reste > 0 or p.avoir):
            encaisser.append((ligne[0], ligne[1], s.reste, ""))
        elif s.reste < 0:
            payer.append(ligne)
        else:
            verifier.append((ligne[0], "Payé en trop : à récupérer.", s.reste, ""))
    total = lambda lignes: sum(x[2] for x in lignes)
    h.append(f'<h2>À encaisser</h2><div class="bloc">{liste(encaisser + ([("Total", "Âge compté au " + format(fin, "%d/%m/%Y"), total(encaisser), "total")] if encaisser else []), "Tout est encaissé.")}</div>')
    h.append(f'<h2>À payer</h2><div class="bloc">{liste(payer + [("Total à payer sur les pièces comptées", "", total(payer), "total")])}'
             + (f"<p><strong>À vérifier à part</strong></p>{liste(verifier)}" if verifier else "") + "</div>")

    # dépenses par compte
    par_compte = {}
    for l in mois.journal:
        if l["compte"].startswith("6"):
            par_compte[l["compte"]] = par_compte.get(l["compte"], 0) + l["debit"] - l["credit"]
    h.append('<h2>Où part l’argent (hors taxes)</h2><div class="bloc"><ul class="liste">')
    maximum = max([v for v in par_compte.values() if v > 0], default=1)
    for compte, v in sorted(par_compte.items(), key=lambda x: (-x[1], x[0])):
        h.append(f'<li><span style="flex:1">{escape(mois.plan.get(compte, "Compte " + compte))}<small>compte {compte}</small>'
                 f'<span class="piste" aria-hidden="true"><span class="barre" style="width:{max(v, 0) * 100 // maximum}%"></span></span>'
                 f"</span>{n(v)}</li>")
    h.append("</ul></div>")

    # détail
    h.append("<h2>D’où viennent les chiffres</h2>")
    for sens, titre in (("vente", "Ventes et avoirs"), ("achat", "Achats")):
        lignes = [(f"{r['piece']} · {r['tiers']}",
                   f"{r['date']:%d/%m/%Y} · HT {txt(r['ht'])} · TVA {txt(r['tva'])} · {r['fichier']}", r["ttc"], "")
                  for r in mois.pieces if r["sens"] == sens and r["statut"] == "retenue"]
        lignes.append(("Total TTC", f"HT {txt(sum(r['ht'] for r in mois.pieces if r['sens'] == sens and r['statut'] == 'retenue'))}",
                       total(lignes), "total"))
        h.append(f'<details class="bloc"><summary>{titre} ({len(lignes) - 1})</summary>{liste(lignes)}</details>')
    banque = [("Solde initial", "", mois.releve.debut, "total")]
    banque += [(r["libelle"], f"{r['date']:%d/%m} · {r['statut']}" + (f" · {r['piece']}" if r["piece"] else ""), r["montant"], "")
               for r in mois.banque]
    banque.append(("Solde final", "Solde initial + mouvements.", mois.releve.fin, "total"))
    h.append(f'<details class="bloc"><summary>Banque ({len(mois.banque)} mouvements)</summary>{liste(banque)}</details>')
    h.append('<p class="second">Fichiers à côté de cette page : <a href="pieces.csv">pieces.csv</a> (chaque original), '
             '<a href="journal.csv">journal.csv</a> (chaque écriture cite son fichier et sa ligne), '
             '<a href="rapprochement.csv">rapprochement.csv</a>, <a href="export-comptable.txt">export-comptable.txt</a> '
             "(pour le comptable).</p>")
    h.append("</main><footer class=\"second\">Brouillon calculé à partir de vos pièces et de votre relevé. "
             "Soldes d’ouverture, stock, amortissements et cotisations non compris.</footer>")
    h.append("""<script>
(function(){var e=document.getElementById('echeance');if(!e)return;
var d=new Date(),a=d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0');
var t=e.textContent.replace('À déposer','était à déposer');
if(a>e.dataset.fin)e.textContent='Date passée : elle '+t;
else if(a>=e.dataset.debut)e.textContent='C’est maintenant : '+e.textContent;})();
</script></body></html>""")
    return "\n".join(h) + "\n"
