import { useCallback, useEffect, useRef, useState } from 'react';
import { AccessibilityInfo, AppState, Modal, ScrollView, StyleSheet, Text, View } from 'react-native';
import { annulerCommande, lireCommande, lireSemaine, type Commande, type Semaine } from '../api';
import { lireJetons, oublierJeton } from '../jetons';
import { ajouterJours, annulationPassee, jourDeParis, jourMois, jourMoisDe, libellePaniers, typo } from '../regles';
import { C, E, R } from '../theme';
import { Alerte, Bandeau, Bouton, LienSite, Pied, Titre, Txt, WEB, styles, web } from '../ui';
import type { VueRN, TexteRN } from '../ui';
import type { Confirmation } from './Commander';

type Ligne = {
  jeton: string; commande: Commande;
  etat?: 'annulation' | 'annulee' | 'trop_tard' | 'echec'; message?: string;
  ailleurs?: boolean; // annulée sans action sur cet écran (par la maraîchère, ou réponse perdue)
};
const LIEUX: Record<string, string> = { ferme: 'À la ferme, 16 h à 19 h', zinc: 'Café Le Zinc Vert, 17 h à 20 h' };

export function MaCommande({ actif, confirmation, onQuitter, onCommander }: {
  actif: boolean; confirmation: Confirmation | null; onQuitter: () => void; onCommander: () => void;
}) {
  const [lignes, setLignes] = useState<Ligne[] | null>(null);
  const [lieux, setLieux] = useState<Semaine['lieux']>([]);
  const [echec, setEchec] = useState(false);
  const [disparue, setDisparue] = useState(false);
  const [aConfirmer, setAConfirmer] = useState<Ligne | null>(null);
  const [, setHorloge] = useState(0);
  const titre = useRef<TexteRN>(null);
  const garder = useRef<VueRN>(null);
  const tour = useRef(0);

  const charger = useCallback(async () => {
    const moi = ++tour.current;
    setEchec(false);
    const jetons = await lireJetons();
    const [semaine, ...reponses] = await Promise.all([
      jetons.length ? lireSemaine() : null,
      ...jetons.map((jeton) => lireCommande(jeton).then((r) => ({ jeton, r }))),
    ]) as [Awaited<ReturnType<typeof lireSemaine>> | null, ...{ jeton: string; r: Awaited<ReturnType<typeof lireCommande>> }[]];
    if (moi !== tour.current) return;
    if (semaine?.ok) setLieux(semaine.corps.lieux);
    const aujourdHui = jourDeParis(new Date());
    const vues: Ligne[] = [];
    let rate = false;
    for (const { jeton, r } of reponses) {
      if (r.ok) {
        const c = r.corps.commande;
        if (c.statut === 'annulee') {
          void oublierJeton(jeton);
          if (c.vendredi >= aujourdHui) vues.push({ jeton, commande: c, etat: 'annulee', ailleurs: true });
        } else if (c.vendredi >= aujourdHui) vues.push({ jeton, commande: c });
        // Retrait passé : plus affichée ; le jeton est oublié avec les données du serveur.
        else if (ajouterJours(c.vendredi, 30) < aujourdHui) void oublierJeton(jeton);
      } else if (r.statut === 404 && r.erreur === 'introuvable') {
        void oublierJeton(jeton);
        setDisparue(true);
      } else rate = true; // le jeton reste
    }
    vues.sort((a, b) => a.commande.vendredi.localeCompare(b.commande.vendredi));
    setLignes((avant) => {
      if (rate && !vues.length && avant?.length) return avant;
      // Une annulation affichée reste à l'écran tant qu'on n'a pas quitté l'onglet, jeton oublié ou non.
      const annulees = (avant ?? []).filter((x) => x.etat === 'annulee' && !vues.some((v) => v.jeton === x.jeton));
      return [...annulees, ...vues];
    });
    setEchec(rate);
  }, []);

  useEffect(() => {
    if (actif) void charger();
    else {
      tour.current++;
      setDisparue(false);
      setAConfirmer(null);
      setLignes((l) => l && l.filter((x) => x.etat !== 'annulee'));
    }
  }, [actif, charger]);
  useEffect(() => {
    if (!actif) return;
    const s = AppState.addEventListener('change', (e) => { if (e === 'active') void charger(); });
    // La limite d'annulation peut passer pendant que l'écran reste ouvert.
    const i = setInterval(() => setHorloge((n) => n + 1), 15_000);
    return () => { s.remove(); clearInterval(i); };
  }, [actif, charger]);

  // Après une commande : le focus va au titre.
  useEffect(() => {
    if (!actif || !confirmation) return;
    const t = setTimeout(() => {
      if (!titre.current) return;
      if (WEB) (titre.current as unknown as HTMLElement).focus();
      else AccessibilityInfo.sendAccessibilityEvent(titre.current, 'focus');
    }, 100);
    return () => clearTimeout(t);
  }, [actif, confirmation]);

  // Après une annulation ou un refus, le bouton disparaît : le focus va au nouvel état.
  const [cible, setCible] = useState<string | null>(null);
  const etats = useRef(new Map<string, VueRN>());
  const noter = (jeton: string) => (n: VueRN | null) => { if (n) etats.current.set(jeton, n); };
  useEffect(() => {
    if (!cible) return;
    const t = setTimeout(() => {
      const n = cible === 'titre' ? titre.current : etats.current.get(cible);
      setCible(null);
      if (!n) return;
      if (WEB) (n as unknown as HTMLElement).focus();
      else AccessibilityInfo.sendAccessibilityEvent(n, 'focus');
    }, 100);
    return () => clearTimeout(t);
  }, [cible]);

  const marquer = (jeton: string, partie: Partial<Ligne>) =>
    setLignes((l) => l && l.map((x) => (x.jeton === jeton ? { ...x, ...partie } : x)));

  async function annuler(ligne: Ligne) {
    setAConfirmer(null);
    onQuitter(); // le bandeau de confirmation n'a plus lieu d'être
    tour.current++; // un chargement en cours ne doit pas remettre l'ancien état
    marquer(ligne.jeton, { etat: 'annulation', message: undefined });
    const r = await annulerCommande(ligne.jeton);
    if (r.ok) {
      await oublierJeton(ligne.jeton);
      marquer(ligne.jeton, { etat: 'annulee', commande: r.corps.commande });
      setCible(ligne.jeton);
    } else if (r.erreur === 'trop_tard') {
      marquer(ligne.jeton, { etat: 'trop_tard' });
      setCible(ligne.jeton);
    } else if (r.statut === 404 && r.erreur === 'introuvable') {
      await oublierJeton(ligne.jeton);
      setDisparue(true);
      setLignes((l) => l && l.filter((x) => x.jeton !== ligne.jeton));
      setCible('titre');
    } else {
      marquer(ligne.jeton, {
        etat: 'echec',
        message: r.statut === 429 ? 'Trop d’essais rapprochés. Patientez un peu, puis réessayez.'
          : r.statut === 0 ? 'L’annulation n’a pas été confirmée. Réessayez avant la limite.'
            : r.message ?? 'Un problème est survenu. Réessayez.',
      });
    }
  }

  const lieuDe = (id: string) => {
    const l = lieux.find((x) => x.id === id);
    return l ? `${l.nom}, ${l.horaire}` : LIEUX[id] ?? id;
  };
  const confirmees = lignes?.filter((l) => l.etat !== 'annulee') ?? [];

  return (
    <ScrollView style={{ flex: 1 }}>
      <View style={styles.page}>
        <Titre ref={titre}>{confirmees.length > 1 ? 'Mes commandes' : 'Ma commande'}</Titre>
        {confirmation && !confirmation.annulee ? <Bandeau texte={`Commande confirmée, ${confirmation.prenom}.`} /> : null}
        {confirmation?.dejaRecue ? (
          <Alerte texte="Votre premier envoi avait bien été reçu : voici la commande enregistrée. Pour la changer, annulez-la puis commandez à nouveau." />
        ) : null}
        {confirmation?.nonGardee ? (
          <Alerte texte="Cet appareil ne peut pas garder votre commande. Notez-la : elle ne sera plus affichée après la fermeture." />
        ) : null}
        {disparue ? <Bandeau texte="Cette commande n’est plus disponible." /> : null}
        {echec ? (
          <Alerte texte="Impossible d’afficher votre commande. Elle reste enregistrée sur cet appareil.">
            <Bouton genre="secondaire" libelle="Réessayer" onPress={() => void charger()} />
          </Alerte>
        ) : null}
        {lignes === null ? <Txt {...web({ role: 'status' })}>Chargement de votre commande…</Txt> : null}

        {lignes?.map((l) => {
          const c = l.commande;
          if (l.etat === 'annulee') {
            return (
              <View key={l.jeton} style={{ gap: E.m }}>
                <View ref={noter(l.jeton)} collapsable={false} accessible={!WEB} {...web({ tabIndex: -1 })}>
                  <Bandeau texte={l.ailleurs
                    ? `La commande du vendredi ${jourMois(c.vendredi)} a été annulée. Votre prénom et votre téléphone ont été effacés.`
                    : 'Commande annulée. Votre prénom et votre téléphone ont été effacés.'}
                  />
                </View>
                <Bouton libelle="Commander à nouveau" onPress={onCommander} />
              </View>
            );
          }
          const passee = l.etat === 'trop_tard' || annulationPassee(c.annulableJusqua, new Date());
          const tropTard = `Il n’est plus possible d’annuler : la limite était le mercredi ${jourMoisDe(c.annulableJusqua)} à 20 h.`;
          return (
            <View key={l.jeton} style={[styles.carte, s.etiquette]} testID="etiquette">
              <View style={s.trou} aria-hidden importantForAccessibility="no-hide-descendants" />
              <Titre niveau={2}>{`Retrait vendredi ${jourMois(c.vendredi)}`}</Titre>
              <Txt>{libellePaniers(c.petits, c.grands)}</Txt>
              <Txt>{lieuDe(c.lieu)}</Txt>
              <Txt genre="titre3" style={{ color: C.betterave }}>{`${c.total} € à payer sur place`}</Txt>
              {passee ? (
                <View style={{ gap: E.s }}>
                  <View ref={noter(l.jeton)} collapsable={false} accessible={!WEB} {...web({ tabIndex: -1 })}>
                    {l.etat === 'trop_tard' ? <Alerte texte={tropTard} /> : <Txt>{tropTard}</Txt>}
                  </View>
                  <LienSite libelle="Assistance" page="assistance" />
                </View>
              ) : (
                <View style={{ gap: E.m }}>
                  <Txt genre="aide">{`Annulation possible jusqu’au mercredi ${jourMoisDe(c.annulableJusqua)} à 20 h.`}</Txt>
                  {l.etat === 'echec' ? <Alerte texte={l.message!} /> : null}
                  <Bouton
                    genre="annuler"
                    occupe={l.etat === 'annulation'}
                    libelle={l.etat === 'annulation' ? 'Annulation…' : l.etat === 'echec' ? 'Réessayer' : 'Annuler la commande'}
                    onPress={() => (l.etat === 'echec' ? void annuler(l) : setAConfirmer(l))}
                  />
                </View>
              )}
            </View>
          );
        })}

        {lignes && !lignes.length && !echec ? (
          <View style={{ gap: E.m }}>
            {disparue ? null : <Txt>Aucune commande pour l’instant.</Txt>}
            <Bouton libelle="Commander un panier" onPress={onCommander} />
          </View>
        ) : null}
        <Pied />
      </View>

      <Modal
        visible={!!aConfirmer}
        transparent
        animationType="none"
        onRequestClose={() => setAConfirmer(null)}
        onShow={() => { setTimeout(() => {
          if (!garder.current) return;
          if (WEB) (garder.current as unknown as HTMLElement).focus();
          else AccessibilityInfo.sendAccessibilityEvent(garder.current, 'focus');
        }, 0); }}
        {...web({ 'aria-labelledby': 'titre-dialogue' })}
      >
        {aConfirmer ? (
          <View style={s.voile}>
            <ScrollView style={s.dialogue} contentContainerStyle={{ padding: E.xl, gap: E.l }} accessibilityViewIsModal>
              <Txt genre="titre2" nativeID="titre-dialogue" accessibilityRole="header" {...web({ 'aria-level': 2 })}>Annuler la commande ?</Txt>
              <Txt>{typo(`Vos paniers du vendredi ${jourMois(aConfirmer.commande.vendredi)} seront remis en vente.`)}</Txt>
              <Bouton ref={garder} genre="secondaire" libelle="Garder ma commande" onPress={() => setAConfirmer(null)} />
              <Bouton genre="annuler" libelle="Oui, annuler" onPress={() => void annuler(aConfirmer)} />
            </ScrollView>
          </View>
        ) : null}
      </Modal>
    </ScrollView>
  );
}

const s = StyleSheet.create({
  etiquette: { alignItems: 'stretch' },
  trou: { width: 16, height: 16, borderRadius: 8, backgroundColor: C.fond, borderWidth: 1.5, borderColor: C.ligne, alignSelf: 'center' },
  voile: { flex: 1, backgroundColor: 'rgba(23,37,28,0.6)', justifyContent: 'center', padding: E.l },
  dialogue: { backgroundColor: C.surface, borderRadius: R.carte, width: '100%', maxWidth: 400, alignSelf: 'center', flexGrow: 0 },
});
