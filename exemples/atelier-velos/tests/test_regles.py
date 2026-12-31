"""Règles R1 à R8 et champs de docs/produit.md, avec les exemples du contrat."""

import re
import sqlite3
import contextlib
import unittest
from datetime import date, datetime

import regles
import stockage
from tests.outils import BaseJetable, compter, demande


class Champs(unittest.TestCase):
    def refus(self, **changements):
        _, erreurs = regles.analyser(demande(**changements))
        return erreurs

    def test_demande_correcte_normalisee(self):
        propre, erreurs = regles.analyser(
            demande(nom="  Zoé Exemple ", telephone=" +33 6.39-98 00 00 ")
        )
        self.assertEqual(erreurs, {})
        self.assertEqual(propre["nom"], "Zoé Exemple")
        self.assertEqual(propre["telephone"], "0639980000")

    def test_champ_manquant_vide_ou_mauvais_type(self):
        for champ in ("prestation", "date", "heure", "nom", "telephone", "cle_envoi"):
            for valeur in (None, "", 12, ["x"], {"a": 1}, True):
                with self.subTest(champ=champ, valeur=valeur):
                    self.assertIn(champ, self.refus(**{champ: valeur}))
            corps = demande()
            del corps[champ]
            self.assertIn(champ, regles.analyser(corps)[1])

    def test_champ_inconnu_non_recopie(self):
        _, erreurs = regles.analyser(demande(commentaire="bonjour"))
        self.assertIn("", erreurs)
        self.assertNotIn("commentaire", erreurs)

    def test_noms_refuses(self):
        for nom in ("A", "x" * 61, "1234", "Jean\x00", "Jean\nDupont", "Jean\u202eDupont",
                    "Jean\ud800", "Jean\u2028Dupont"):
            with self.subTest(nom=repr(nom)):
                self.assertEqual(
                    self.refus(nom=nom), {"nom": "Indiquez votre nom (2 à 60 caractères)."}
                )
        for nom in ("Al", "x" * 60, "N'Diaye-Le Goff"):
            with self.subTest(nom=nom):
                self.assertEqual(self.refus(nom=nom), {})

    def test_telephones(self):
        for numero in ("0039980000", "063998000", "06399800000", "+44 20 7946 0000",
                       "06 39 98 00 0a", "0" + "6" * 30, "06 39 98 00 00" + " x",
                       "０６３９９８００００", "0 6 3 9 9 8 0 0 0 0 0 0"):
            with self.subTest(numero=numero):
                self.assertIn("telephone", self.refus(telephone=numero))
        for numero in ("0639980000", "06.39.98.00.00", "06-39-98-00-00", "+33639980000",
                       "06\u00a039\u00a098\u00a000\u00a000"):
            with self.subTest(numero=numero):
                self.assertEqual(self.refus(telephone=numero), {})

    def test_dates_et_heures_mal_formees(self):
        for valeur in ("2027-02-30", "05/01/2027", "20270105", "2027-1-5", "2027-W01-2"):
            with self.subTest(date=valeur):
                self.assertIn("date", self.refus(date=valeur))
        for valeur in ("10:00", "10h30", "9:00"):
            with self.subTest(heure=valeur):
                self.assertIn("heure", self.refus(heure=valeur))


class Agenda(unittest.TestCase):
    def test_r1_ouvert_du_mardi_au_samedi(self):
        ouverts = [regles.est_ouvert(date(2027, 1, jour)) for jour in range(4, 11)]
        self.assertEqual(ouverts, [False, True, True, True, True, True, False])
        self.assertEqual(regles.HEURES, ("09:00", "10:30", "14:00", "15:30", "17:00"))

    def test_r3_horizon(self):
        aujourdhui = date(2026, 12, 31)
        self.assertTrue(regles.dans_horizon(aujourdhui, aujourdhui))
        self.assertTrue(regles.dans_horizon(date(2027, 1, 30), aujourdhui))
        self.assertFalse(regles.dans_horizon(date(2027, 2, 2), aujourdhui))
        self.assertFalse(regles.dans_horizon(date(2027, 1, 31), aujourdhui))
        self.assertFalse(regles.dans_horizon(date(2026, 12, 30), aujourdhui))

    def test_r4_delai_de_soixante_minutes(self):
        jour = date(2027, 1, 5)
        a_13h15 = datetime(2027, 1, 5, 13, 15)
        self.assertFalse(regles.assez_tot(jour, "14:00", a_13h15))
        self.assertTrue(regles.assez_tot(jour, "15:30", a_13h15))
        self.assertTrue(regles.assez_tot(jour, "14:00", datetime(2027, 1, 5, 13, 0)))
        self.assertFalse(regles.assez_tot(jour, "14:00", datetime(2027, 1, 5, 13, 0, 1)))


class Stock(BaseJetable, unittest.TestCase):
    def setUp(self):
        super().setUp()
        stockage.preparer(self.base)
        self.maintenant = datetime(2027, 1, 5, 8, 0)

    def reserver(self, corps):
        return stockage.reserver(self.base, corps, self.maintenant)

    def refus(self, corps):
        with self.assertRaises(regles.Refus) as capture:
            self.reserver(corps)
        return capture.exception

    def test_r2_deux_places_toutes_prestations(self):
        self.reserver(demande(prestation="crevaison"))
        self.reserver(demande(prestation="revision"))
        refus = self.refus(demande(prestation="reglage"))
        self.assertEqual((refus.statut, refus.code), (409, "creneau_complet"))
        self.assertEqual(compter(self.base), 2)

    def test_r2_la_base_refuse_aussi_une_ecriture_directe(self):
        self.reserver(demande())
        self.reserver(demande())
        with contextlib.closing(sqlite3.connect(self.base)) as connexion:
            for place in (1, 2, 3):
                with self.subTest(place=place), self.assertRaises(sqlite3.IntegrityError):
                    connexion.execute(
                        "INSERT INTO reservations (reference, cle_envoi, prestation, date,"
                        " heure, place, nom, telephone) VALUES (?,?,?,?,?,?,?,?)",
                        (f"RT-{place}", f"cle-{place}", "crevaison", "2027-01-05", "10:30",
                         place, "Direct", "0639980000"),
                    )

    def test_r5_rejeu_meme_reference_meme_complet(self):
        corps = demande()
        premiere, cree = self.reserver(corps)
        self.assertTrue(cree)
        self.reserver(demande())
        rejouee, cree = self.reserver(corps)
        self.assertFalse(cree)
        self.assertEqual(rejouee, premiere)
        self.assertEqual(compter(self.base), 2)

    def test_r5_rejeu_apres_le_delai_de_r4(self):
        corps = demande()
        premiere, _ = self.reserver(corps)
        self.maintenant = datetime(2027, 1, 5, 10, 15)
        self.assertEqual(self.reserver(corps), (premiere, False))

    def test_r5_cle_reutilisee_avec_un_autre_contenu(self):
        corps = demande()
        self.reserver(corps)
        for champ, valeur in (("nom", "Autre Personne"), ("heure", "14:00"),
                              ("telephone", "0639980001"), ("date", "2027-01-06"),
                              ("prestation", "revision")):
            with self.subTest(champ=champ):
                refus = self.refus({**corps, champ: valeur})
                self.assertEqual((refus.statut, refus.code), (409, "cle_reutilisee"))
        self.assertEqual(compter(self.base), 1)

    def test_r6_pas_de_dedoublonnage_par_telephone(self):
        self.reserver(demande())
        self.reserver(demande())
        self.assertEqual(compter(self.base), 2)

    def test_r7_reference(self):
        reponse, _ = self.reserver(demande())
        self.assertRegex(reponse["reference"], r"^RT-[23456789ABCDEFGHJKMNPQRSTUVWXYZ]{6}$")
        self.assertEqual(set(reponse), {"reference", "prestation", "date", "heure"})

    def test_r8_conservation_trente_jours(self):
        self.reserver(demande())
        self.assertEqual(stockage.purger(self.base, date(2027, 2, 4)), 0)
        self.assertEqual(compter(self.base), 1)
        self.assertEqual(stockage.purger(self.base, date(2027, 2, 5)), 1)
        self.assertEqual(compter(self.base), 0)

    def test_r8_purge_a_chaque_reservation_recue_meme_refusee(self):
        self.reserver(demande())
        self.maintenant = datetime(2027, 2, 5, 8, 0)
        self.refus(demande(nom=""))
        self.assertEqual(compter(self.base), 0)

    def test_suppression_efface_les_octets_et_libere_la_place(self):
        reponse, _ = self.reserver(demande(nom="Aiguille Introuvable"))
        self.assertTrue(stockage.supprimer(self.base, reponse["reference"]))
        self.assertFalse(stockage.supprimer(self.base, reponse["reference"]))
        for fichier in self.base.parent.iterdir():
            self.assertNotIn(b"Aiguille Introuvable", fichier.read_bytes())
        self.reserver(demande())
        self.reserver(demande())

    def test_base_lisible_par_son_seul_proprietaire(self):
        self.assertEqual(self.base.stat().st_mode & 0o777, 0o600)


if __name__ == "__main__":
    unittest.main()
