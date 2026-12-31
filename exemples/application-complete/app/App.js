import { useCallback, useEffect, useRef, useState } from 'react';
import { AppState, BackHandler, Image, KeyboardAvoidingView, ScrollView, StyleSheet, Text, View } from 'react-native';
import { SafeAreaProvider, useSafeAreaInsets } from 'react-native-safe-area-context';
import { StatusBar } from 'expo-status-bar';
import { C, T } from './src/ui/theme';
import { Pied, web } from './src/ui/composants';
import { Barre, ONGLETS } from './src/ui/Barre';
import { Commander } from './src/ecrans/Commander';
import { Confirmation } from './src/ecrans/Confirmation';
import { MaCommande } from './src/ecrans/MaCommande';
import { BASE_API, SANS_SERVEUR } from './src/config';
import { creerApi } from './src/logique/api.mjs';
import { creerMagasin } from './src/logique/magasin.mjs';
import { actualiser } from './src/logique/parcours.mjs';
import { SAISIE_VIDE } from './src/logique/saisie.mjs';
import { alea } from './src/plateforme/alea';
import { coffre, preparerCoffre } from './src/plateforme/coffre';
import { retirerRappel } from './src/plateforme/rappel';

const api = creerApi({ base: BASE_API });
const magasin = creerMagasin(coffre, alea);
const coffrePret = preparerCoffre();
const ecranDeLAdresse = () => (web && window.location.pathname.replace(/\/$/, '').endsWith('/ma-commande') ? 'ma-commande' : 'commander');

function Application() {
  const marges = useSafeAreaInsets();
  const defilement = useRef(null);
  const [ecran, setEcran] = useState(ecranDeLAdresse);
  const [aChange, setAChange] = useState(false);
  const [confirmation, setConfirmation] = useState(null);
  const [semaine, setSemaine] = useState({ etat: 'chargement' });
  const [saisie, setSaisie] = useState(SAISIE_VIDE);
  const [vendrediVu, setVendrediVu] = useState(null);
  const [enAttente, setEnAttente] = useState(false);
  const [cartes, setCartes] = useState(null);
  const saisieCommencee = useRef(false);
  saisieCommencee.current = saisie !== SAISIE_VIDE;

  const recharger = useCallback(async () => {
    setSemaine((s) => (s.etat === 'ok' ? s : { etat: 'chargement' }));
    const r = await api.semaine();
    if (!r.ok) return setSemaine((s) => (s.etat === 'ok' ? s : { etat: 'echec' }));
    setSemaine({ etat: 'ok', donnees: r.donnees });
    // Une saisie commencée reste liée à la date qu'elle a vue : un changement doit être montré (R3).
    setVendrediVu((vu) => (vu && saisieCommencee.current ? vu : r.donnees.vendredi));
  }, []);

  const actualiserCommandes = useCallback(async () => {
    await coffrePret;
    const connues = await magasin.entrees();
    setCartes((avant) => avant ?? (connues.length ? connues : null));
    const r = await actualiser({ api, magasin });
    setCartes(r.cartes);
    await Promise.all(r.rappelsADefaire.map(retirerRappel));
  }, []);

  useEffect(() => {
    if (SANS_SERVEUR) return undefined;
    recharger();
    coffrePret.then(() => magasin.envoi()).then((e) => setEnAttente(e.enAttente), () => {});
    actualiserCommandes().catch(() => setCartes([]));
    const retour = AppState.addEventListener('change', (etat) => {
      if (etat !== 'active') return;
      recharger();
      actualiserCommandes().catch(() => {});
    });
    return () => retour.remove();
  }, []);

  const afficher = useCallback((id) => {
    setEcran(id);
    setConfirmation(null);
    setAChange(true);
    defilement.current?.scrollTo({ y: 0, animated: false });
    recharger();
    if (id === 'ma-commande') actualiserCommandes().catch(() => {});
  }, []);

  const aller = useCallback((id) => {
    const { chemin } = ONGLETS.find((o) => o.id === id);
    if (web && window.location.pathname !== chemin) window.history.pushState(null, '', chemin);
    afficher(id);
  }, []);

  useEffect(() => {
    if (web) {
      const retour = () => afficher(ecranDeLAdresse());
      window.addEventListener('popstate', retour);
      return () => window.removeEventListener('popstate', retour);
    }
    // Bouton « retour » d'Android : revenir à la commande avant de quitter.
    const retour = BackHandler.addEventListener('hardwareBackPress', () => {
      if (ecran === 'commander' && !confirmation) return false;
      aller('commander');
      return true;
    });
    return () => retour.remove();
  }, [ecran, confirmation]);

  useEffect(() => {
    if (web) document.title = `${ONGLETS.find((o) => o.id === ecran).titre} – Les Paniers de Lysande`;
  }, [ecran]);

  function commandeRecue(resultat) {
    setSaisie(SAISIE_VIDE);
    saisieCommencee.current = false;
    setVendrediVu(null);
    setCartes((avant) => [...(avant ?? []).filter((c) => c.commande.reference !== resultat.entree.commande.reference), ...(resultat.gardee ? [{ ...resultat.entree, aJour: true }] : [])]);
    if (resultat.issue === 'annulee') return aller('ma-commande');
    setConfirmation(resultat);
    setAChange(true);
    defilement.current?.scrollTo({ y: 0, animated: false });
    recharger();
  }

  const app = {
    api, magasin, semaine, saisie, setSaisie, vendrediVu, setVendrediVu, enAttente, setEnAttente,
    cartes, setCartes, recharger, actualiserCommandes, commandeRecue,
  };

  return (
    <KeyboardAvoidingView behavior="padding" enabled={!web} style={s.racine}>
      <View role="banner" style={[s.entete, { paddingTop: marges.top, paddingLeft: marges.left, paddingRight: marges.right }]}>
        <View style={s.marque}>
          <Image source={require('./assets/signe.png')} style={s.signe} alt="" aria-hidden />
          <Text translate="no" style={[T.fort, s.nom]}>Les Paniers de Lysande</Text>
        </View>
      </View>
      <ScrollView
        ref={defilement}
        keyboardShouldPersistTaps="handled"
        contentContainerStyle={[s.contenu, { paddingLeft: 16 + marges.left, paddingRight: 16 + marges.right }]}
      >
        <View role="main" style={s.colonne}>
          {SANS_SERVEUR ? (
            <Text style={T.texte}>Cette version de l’application n’est reliée à aucun serveur : elle ne peut pas prendre de commande.</Text>
          ) : ecran === 'ma-commande' ? (
            <MaCommande app={app} focaliser={aChange} commanderUnPanier={() => aller('commander')} />
          ) : confirmation ? (
            <Confirmation app={app} resultat={confirmation} voir={() => aller('ma-commande')} />
          ) : (
            <Commander app={app} focaliser={aChange} allerA={(y) => defilement.current?.scrollTo({ y: Math.max(0, y), animated: true })} />
          )}
        </View>
        <View style={s.colonne}><Pied /></View>
      </ScrollView>
      <Barre actif={ecran} aller={aller} />
    </KeyboardAvoidingView>
  );
}

export default function App() {
  return (
    <SafeAreaProvider>
      <StatusBar style="dark" />
      <Application />
    </SafeAreaProvider>
  );
}

const s = StyleSheet.create({
  racine: { flex: 1, backgroundColor: C.fond },
  entete: { borderBottomWidth: 1, borderBottomColor: C.filet, backgroundColor: C.fond },
  marque: { flexDirection: 'row', alignItems: 'center', gap: 8, paddingHorizontal: 16, paddingVertical: 8, width: '100%', maxWidth: 560, alignSelf: 'center' },
  signe: { width: 32, height: 32 },
  nom: { flexShrink: 1 },
  contenu: { paddingTop: 16, paddingBottom: 24, flexGrow: 1 },
  colonne: { width: '100%', maxWidth: 528, alignSelf: 'center' },
});
