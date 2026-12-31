"""Calculs de calculs.md. Lancer : python3 -I calculs.py (lit commandes.csv, ne modifie rien).
Fractions exactes : arrondi seulement à l'affichage. F = fourni (notes.md), E = estimé."""
import csv
from collections import Counter, defaultdict
from fractions import Fraction as Fr
from math import ceil, floor
from pathlib import Path

# --- Fournis ---
PRIX = {"Quai": Fr("9.50"), "Phare": Fr("11.00"), "Brume": Fr("12.50")}   # TTC
COUT = {"Quai": Fr("3.10"), "Phare": Fr("3.90"), "Brume": Fr("4.60")}     # HT
EMB, PORT, PREPA = Fr("0.45"), Fr("5.20"), Fr("1.50")
TVA, TX, FIXE = Fr("0.055"), Fr("0.015"), Fr("0.25")
REMISE, PLAFOND = Fr("0.10"), 60
# --- Estimé : un envoi coûte le même prix pour 1, 2 ou 3 sachets (notes.md ne chiffre que 2) ---
ENVOI = PORT + PREPA
MOIS = 6  # juin à novembre 2026


def e(x, n=2):
    return f"{float(x):.{n}f}".replace(".", ",")


def frais(ttc):
    return TX * ttc + FIXE


# ---------------- 1. Données ----------------
with open(Path(__file__).with_name("commandes.csv"), encoding="utf-8-sig", newline="") as f:
    brut = list(csv.DictReader(f, delimiter=";"))
for l in brut:
    l["n"] = int(l["sachets"])
    l["ttc"] = Fr(l["montant_ttc"].replace(",", "."))
vus, sans_doublon, doublons = set(), [], []
for l in brut:
    cle = (l["commande"], l["date"], l["client"], l["cafe"], l["n"], l["ttc"])
    (doublons if cle in vus else sans_doublon).append(l)
    vus.add(cle)
tests = [l for l in sans_doublon if l["client"] == "0"]
net = [l for l in sans_doublon if l["client"] != "0"]
ecarts = [l for l in brut if l["n"] * PRIX[l["cafe"]] != l["ttc"]]
desordre = [b["commande"] for a, b in zip(brut, brut[1:]) if b["date"] < a["date"]]
nums = {int(l["commande"][1:]) for l in net}
print("== Données")
print("lignes brutes", len(brut), "| doublons retirés", [l["commande"] for l in doublons],
      "| essais client 0 retirés", [(l["commande"], l["n"], e(l["ttc"])) for l in tests], "| lignes gardées", len(net))
print("montant != sachets x prix :", len(ecarts), "| dates hors ordre :", desordre,
      "| numéros manquants :", len(set(range(min(nums), max(nums) + 1)) - nums))
print("sachets par commande :", sorted(Counter(l["n"] for l in net).items()))
assert len(net) + len(doublons) + len(tests) == len(brut)

clients = defaultdict(list)
for l in net:
    clients[l["client"]].append(l)
print("clients", len(clients), "| sachets", sum(l["n"] for l in net), "| CA TTC", e(sum(l["ttc"] for l in net)))
deja = set()
for m in sorted({l["date"][:7] for l in net}):
    du_mois = [l for l in net if l["date"][:7] == m]
    ids = {l["client"] for l in du_mois}
    print(f"  {m} : {len(du_mois)} commandes, {sum(l['n'] for l in du_mois)} sachets, "
          f"{len(ids)} clients dont {len(ids - deja)} jamais vus depuis juin")
    deja |= ids


# ---------------- 2. Marge par colis ----------------
def colis(remise=REMISE, port_client_ht=0, envoi=True, baisse=0, hausse=0):
    """Marge HT d'un colis Quai + Phare. baisse : sur le prix d'abonnement ; hausse : sur tous les coûts."""
    base = (PRIX["Quai"] + PRIX["Phare"]) * (1 - remise) * (1 - baisse)
    ttc = base + port_client_ht * (1 + TVA)
    cout = COUT["Quai"] + COUT["Phare"] + 2 * EMB + (ENVOI if envoi else 0) + frais(ttc)
    return ttc / (1 + TVA) - cout * (1 + hausse)


m = colis()
ttc_abo = (PRIX["Quai"] + PRIX["Phare"]) * (1 - REMISE)
# second chemin : tout en TTC puis une seule division
m2 = (ttc_abo - (1 + TVA) * (Fr("3.10") + Fr("3.90") + Fr("0.90") + Fr("6.70") + frais(ttc_abo))) / (1 + TVA)
assert m == m2
boutique = (PRIX["Quai"] + PRIX["Phare"]) / (1 + TVA) - COUT["Quai"] - COUT["Phare"] - 2 * EMB
ligneA = boutique - frais(PRIX["Quai"] + PRIX["Phare"])
ligneB = ligneA - ENVOI
print("\n== Marge HT par colis Quai+Phare")
print("abonnement : prix TTC", e(ttc_abo), "| HT", e(ttc_abo / (1 + TVA)), "| marchandise 7,00 | emballage", e(2 * EMB),
      "| envoi", e(ENVOI), "| paiement", e(frais(ttc_abo)), "| MARGE", e(m), f"({e(100 * m / (ttc_abo / (1 + TVA)), 1)} % du HT)")
print("boutique (sans frais de paiement, E)", e(boutique), "| en ligne A (port payé par le client)", e(ligneA),
      "| en ligne B (port offert)", e(ligneB))
print("écart abonnement - boutique", e(m - boutique), "| - ligne A", e(m - ligneA), "| - ligne B", e(m - ligneB))
print("mois plein, 60 nouveaux abonnés :", e(PLAFOND * m), "| par an :", e(12 * PLAFOND * m))
print("prix TTC pour marge nulle :", e((COUT["Quai"] + COUT["Phare"] + 2 * EMB + ENVOI + FIXE) / (1 / (1 + TVA) - TX)))


# ---------------- 3. Cannibalisation ----------------
def reguliers(seuil):
    return [k for k, v in clients.items() if len({o["date"][:7] for o in v if o["cafe"] != "Brume"}) >= seuil]


def marge_actuelle(ids, port_offert):
    """Marge mensuelle moyenne (juin-nov.) tirée aujourd'hui des achats Quai/Phare de ces clients."""
    lignes = [o for k in ids for o in clients[k] if o["cafe"] != "Brume"]
    envoi = ENVOI if port_offert else 0
    a = sum(o["ttc"] / (1 + TVA) - o["n"] * (COUT[o["cafe"]] + EMB) - frais(o["ttc"]) - envoi for o in lignes)
    # second chemin : par totaux
    b = (sum(o["ttc"] for o in lignes) / (1 + TVA) - sum(o["n"] * (COUT[o["cafe"]] + EMB) for o in lignes)
         - TX * sum(o["ttc"] for o in lignes) - len(lignes) * (FIXE + envoi))
    assert a == b
    return a / MOIS


print("\n== Clients réguliers Quai/Phare (mois distincts avec achat, sur 6)")
for s in (2, 3, 4, 5):
    ids = reguliers(s)
    lignes = [o for k in ids for o in clients[k] if o["cafe"] != "Brume"]
    deux = sum({"Quai", "Phare"} <= {o["cafe"] for o in clients[k]} for k in ids)
    print(f"seuil {s} mois : {len(ids)} clients, dont {deux} achètent Quai ET Phare ; {len(lignes)} commandes, "
          f"{sum(o['n'] for o in lignes)} sachets, {e(Fr(sum(o['n'] for o in lignes), MOIS * len(ids)))} sachet/client/mois")
    for nom, offert in (("A port payé", False), ("B port offert", True)):
        avant = marge_actuelle(ids, offert)
        apres = len(ids) * m
        perte = avant - apres
        neufs = max(0, ceil(perte / m))
        print(f"   {nom} : marge/mois avant {e(avant)} | après bascule de tous {e(apres)} | perte {e(perte)} "
              f"| nouveaux abonnés pour l'annuler {neufs} | colis nécessaires {len(ids) + neufs}")

R = reguliers(3)  # définition retenue : au moins 3 mois sur 6


def gain(s, nouveaux, offert, marge=m):
    """Gain mensuel : s réguliers basculent (au coût moyen des réguliers), plus des nouveaux."""
    par_regulier = marge_actuelle(R, offert) / len(R)
    return (s + nouveaux) * marge - s * par_regulier


print("\n== Scénarios à plafond 60 (cas A et B)")
for s in (0, 5, 11, 22):
    for nom, offert in (("A", False), ("B", True)):
        besoin = max(0, ceil(-gain(s, 0, offert) / m))
        print(f"{s:2d} réguliers basculent, cas {nom} : nouveaux pour zéro {besoin:2d} | colis {s + besoin:2d} "
              f"| gain si plafond rempli {e(gain(s, PLAFOND - s, offert))}")
pa = marge_actuelle(R, False) / len(R)
print("marge/mois d'un régulier, cas A", e(pa), "| cas B", e(marge_actuelle(R, True) / len(R)),
      "| réguliers max parmi 60 abonnés avant perte (A)", floor(PLAFOND * m / pa))

# ---------------- 4. Résistance ----------------
print("\n== Résistance (un changement à la fois)")
for nom, marge, vol in (("base", m, 1), ("prix -10 %", colis(baisse=Fr("0.10")), 1),
                        ("ventes -20 %", m, Fr("0.8")), ("coûts +15 %", colis(hausse=Fr("0.15")), 1)):
    q = int(PLAFOND * vol)
    print(f"{nom:13s}: marge/colis {e(marge)} | 60 nouveaux visés {q} colis = {e(q * marge)} /mois", end="")
    s, n = int(11 * vol), int(49 * vol)
    print(f" | 11 basculés + 49 nouveaux, cas A : {e(gain(s, n, False, marge))}")
print("prix -10 % et coûts +15 % ensemble :", e(colis(baisse=Fr('0.10'), hausse=Fr('0.15'))))

# ---------------- 5. Variantes ----------------
print("\n== Variantes (marge/colis ; 22 réguliers basculent : nouveaux nécessaires A / B)")
for nom, kw in (
    ("offre de notes.md (-10 %, port offert)", {}),
    ("-5 %, port offert", dict(remise=Fr("0.05"))),
    ("0 %, port offert", dict(remise=Fr(0))),
    ("-10 %, port partagé 3,35 HT", dict(port_client_ht=ENVOI / 2)),
    ("-10 %, port payé 6,70 HT", dict(port_client_ht=ENVOI)),
    ("-10 %, retrait en boutique", dict(envoi=False)),
):
    v = colis(**kw)
    besoins = [max(0, ceil(-gain(22, 0, o, v) / v)) for o in (False, True)]
    client = (PRIX["Quai"] + PRIX["Phare"]) * (1 - kw.get("remise", REMISE)) + kw.get("port_client_ht", 0) * (1 + TVA)
    print(f"{nom:40s} client paie {e(client)} TTC | marge {e(v)} | x60 {e(60 * v)} | nouveaux {besoins[0]} / {besoins[1]} "
          f"| test coûts +15 % {e(colis(hausse=Fr('0.15'), **kw))}")

# ---------------- 6. Compléments cités dans calculs.md ----------------
print("\n== Compléments")
auj = PRIX["Quai"] + PRIX["Phare"] + ENVOI * (1 + TVA)
print("cas A, le client paie aujourd'hui en ligne", e(auj), "TTC (E : port refacturé au coût) | rabais réel de l'abonnement",
      e(100 * (1 - ttc_abo / auj), 1), "%")
for c in PRIX:
    print(f"cas B, commande d'un seul sachet {c} : marge", e(PRIX[c] / (1 + TVA) - COUT[c] - EMB - frais(PRIX[c]) - ENVOI))
print("essai proposé : 15 abonnés x marge port payé =", e(15 * colis(port_client_ht=ENVOI)), "/mois")

# ---------------- 7. Capacité : deux lectures des 60 colis ----------------
# Lecture 1 : 60 places pour les seuls abonnements (les commandes actuelles ne sont pas expédiées).
# Lecture 2 (E) : chaque commande en ligne = un colis expédié, qui compte dans les 60.
par_mois = Counter(l["date"][:7] for l in net)
moy = Fr(len(net), MOIS)
lib = Fr(sum(o["cafe"] != "Brume" for k in R for o in clients[k]), MOIS * len(R))  # colis libérés par régulier basculé
assert moy == Fr(sum(par_mois.values()), len(par_mois))
print("\n== Capacité, lecture 2")
recents = [par_mois[f"2026-{m_:02d}"] for m_ in (8, 9, 10, 11)]
print("commandes/mois août-nov.", min(recents), "à", max(recents), "| places restantes", 60 - max(recents), "à", 60 - min(recents),
      "| moyenne juin-nov.", e(moy), "| colis libérés par régulier", e(lib), "soit 22 :", e(22 * lib))


def neufs_max(s, base):
    """Nouveaux abonnés possibles : 60 - (commandes actuelles - libérées) - s basculés."""
    return floor(PLAFOND - (base - s * lib) - s)


for s in (0, 5, 11, 22):
    for nom, offert in (("A", False), ("B", True)):
        n = neufs_max(s, moy)
        besoin = max(0, ceil(-gain(s, 0, offert) / m))
        print(f"{s:2d} basculés, cas {nom} : nouveaux possibles {n} (de {neufs_max(s, max(recents))} à {neufs_max(s, min(recents))}) "
              f"| nécessaires {besoin} | gain plafond rempli {e(gain(s, n, offert))}")
for nom, offert in (("A", False), ("B", True)):
    ok = [s for s in range(23) if gain(s, neufs_max(s, moy), offert) >= 0]
    print(f"cas {nom} : gain >= 0 possible jusqu'à {max(ok)} réguliers basculés")
pp = colis(port_client_ht=ENVOI)
n0 = neufs_max(0, moy)
print("maximum, tous nouveaux : notes", n0, "x marge =", e(n0 * m), "| port payé", e(n0 * pp))
print("22 basculés + 50 nouveaux : colis total", e(moy - 22 * lib + 72))

# ---------------- 8. 20 places (offre.md) ----------------
print("\n== 20 abonnés : s réguliers + (20 - s) nouveaux")
for nom, v in (("notes.md", m), ("port payé", pp)):
    for s in (0, 5, 10, 15, 20):
        print(f"{nom:9s} {s:2d} réguliers : cas A {e(gain(s, 20 - s, False, v))} | cas B {e(gain(s, 20 - s, True, v))}")
for nom, offert in (("A", False), ("B", True)):
    print(f"notes.md cas {nom} : gain >= 0 jusqu'à", max(s for s in range(21) if gain(s, 20 - s, offert) >= 0), "réguliers sur 20")
print("20 abonnés, résistance tous nouveaux : prix -10 %", e(20 * colis(baisse=Fr('0.10'))), "| 16 abonnés", e(16 * m),
      "| coûts +15 %", e(20 * colis(hausse=Fr('0.15'))))
print("essai, 15 basculés tous réguliers, port payé : cas A", e(gain(15, 0, False, pp)), "| cas B", e(gain(15, 0, True, pp)))

# ---------------- 9. Bascule boutique -> abonnement ----------------
# E : un client de boutique achetait déjà 1 Quai + 1 Phare par mois. "Nouveau" = n'achetait nulle part.
print("\n== Un client de boutique bascule : écart de marge par mois ; nouveaux pour le compenser")
pr = colis(envoi=False)
for nom, v in (("-10 % port offert", m), ("-5 % port offert", colis(remise=Fr("0.05"))), ("0 % port offert", colis(remise=Fr(0))),
               ("port partagé", colis(port_client_ht=ENVOI / 2)), ("port payé", pp), ("retrait", pr)):
    print(f"{nom:18s} écart {e(v - boutique)} | nouveaux par client de boutique basculé {e((boutique - v) / v)}")
print("20 abonnés tous venus de la boutique : port offert", e(20 * (m - boutique)), "| port payé", e(20 * (pp - boutique)))
print("essai 15 paiements : 12 nouveaux + 3 boutique", e(12 * pp + 3 * (pp - boutique)),
      "| 12 nouveaux + 3 réguliers cas A", e(12 * pp + 3 * (pp - pa)))
