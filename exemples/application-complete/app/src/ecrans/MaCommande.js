import { useEffect, useRef, useState } from 'react';
import { Modal, ScrollView, StyleSheet, Text, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { C, T } from '../ui/theme';
import { Bouton, Message, SousTitre, Titre, annoncer, web } from '../ui/composants';
import { dateLongue, euros, jourMois, lieuEtHoraires, limite, majuscule, momentLocal, paniers, INSEC } from '../logique/format.mjs';
import { NUMERO_MARAICHERE } from '../logique/textes.mjs';
import { annuler } from '../logique/parcours.mjs';
import { retirerRappel } from '../plateforme/rappel';

function Carte({ entree, demander, echec }) {
  const { commande, lieu, aJour } = entree;
  const lim = limite(commande.limiteAnnulation);
  const active = commande.etat === 'active';
  return (
    <View style={s.carte}>
      <SousTitre>{majuscule(dateLongue(commande.vendredi))}</SousTitre>
      <Text style={T.texte}>{`${paniers(commande.petit, commande.grand)}, ${lieuEtHoraires(lieu)}.`}</Text>
      {active ? <Text style={[T.fort, T.chiffres]}>{`${euros(commande.totalCentimes)} à payer sur place`}</Text> : null}
      {!active ? (
        <Text style={T.texte}>
          {commande.annuleePar === 'maraichere'
            ? `Cette commande a été annulée par la maraîchère. Question${INSEC}? ${NUMERO_MARAICHERE}`
            : 'Commande annulée. Les paniers sont remis à disposition.'}
        </Text>
      ) : (
        <>
          <Text style={T.fort}>Enregistrée</Text>
          {commande.annulable ? (
            <>
              <Text style={T.texte}>{`Annulation possible jusqu’au ${lim.court} à ${lim.heure}.`}</Text>
              <Bouton
                titre="Annuler" secondaire inactif={!aJour} onPress={() => demander(entree)}
                aria-label={`Annuler la commande du ${jourMois(commande.vendredi)}`}
              />
            </>
          ) : (
            <Text style={T.texte}>{`La limite du mercredi 20${INSEC}h est passée${INSEC}: l’annulation n’est plus possible ici. En cas d’empêchement, appelez ${NUMERO_MARAICHERE}.`}</Text>
          )}
          <Message role="alert" style={[T.texte, { color: C.erreur }]}>{echec ? '! L’annulation n’a pas été confirmée. Réessayez.' : null}</Message>
        </>
      )}
    </View>
  );
}

export function MaCommande({ app, focaliser, commanderUnPanier }) {
  const { cartes, setCartes, actualiserCommandes } = app;
  const [aAnnuler, setAAnnuler] = useState(null);
  const [echec, setEchec] = useState(null);
  const [annonce, setAnnonce] = useState('');
  const [envoi, setEnvoi] = useState(false);
  const garder = useRef(null);
  const enCours = useRef(false);
  const resultat = useRef(null);
  const marges = useSafeAreaInsets();

  // Le bouton « Annuler » disparaît avec l'annulation : le focus va sur ce qui vient de se passer.
  useEffect(() => {
    if (!annonce || aAnnuler) return undefined;
    if (!web) return annoncer(annonce);
    const suite = setTimeout(() => resultat.current?.focus(), 50);
    return () => clearTimeout(suite);
  }, [annonce, aAnnuler]);

  async function confirmer() {
    if (enCours.current) return;
    enCours.current = true;
    setEnvoi(true);
    const ref = aAnnuler.commande.reference;
    setEchec(null);
    setAnnonce('');
    try {
      const r = await annuler(app, aAnnuler);
      if (r.issue === 'echec') setEchec(ref);
      else {
        setCartes((liste) => liste.map((c) => (c.commande.reference === ref ? r.entree : c)));
        if (r.rappelADefaire) await retirerRappel(r.rappelADefaire);
        setAnnonce(r.issue === 'annulee' ? 'Commande annulée.' : 'La limite est passée.');
        app.recharger();
      }
    } catch {
      setEchec(ref);
    } finally {
      enCours.current = false;
      setEnvoi(false);
      setAAnnuler(null);
    }
  }

  const horsReseau = cartes?.filter((c) => c.aJour === false) ?? [];
  return (
    <View style={s.bloc}>
      <Titre focaliser={focaliser}>Ma commande</Titre>
      {horsReseau.length ? (
        <View style={s.bandeau} role="status">
          <Message style={T.texte}>{`Dernière version connue (${momentLocal(horsReseau.map((c) => c.luLe).sort()[0])}). Connectez-vous pour annuler.`}</Message>
          <Bouton titre="Réessayer" secondaire onPress={actualiserCommandes} />
        </View>
      ) : null}
      <Text ref={resultat} tabIndex={-1} role="status" style={T.petit}>{annonce}</Text>
      {cartes === null ? <Text style={T.texte}>Chargement…</Text> : null}
      {cartes?.length === 0 ? (
        <>
          <Text style={T.texte}>Aucune commande sur cet appareil.</Text>
          <Bouton titre="Commander un panier" onPress={commanderUnPanier} />
        </>
      ) : null}
      {cartes?.map((c) => <Carte key={c.commande.reference} entree={c} demander={setAAnnuler} echec={echec === c.commande.reference} />)}

      {aAnnuler ? (
        <Modal
          transparent visible animationType="none"
          // Sans cette liste, iOS garde la fenêtre en portrait.
          supportedOrientations={['portrait', 'landscape']}
          aria-label={`Annuler votre commande du ${jourMois(aAnnuler.commande.vendredi)}${INSEC}?`}
          onRequestClose={() => { if (!envoi) setAAnnuler(null); }}
          onShow={() => { if (web) garder.current?.focus(); }}
        >
          <ScrollView
            style={s.voile}
            contentContainerStyle={[s.centre, { paddingTop: 16 + marges.top, paddingBottom: 16 + marges.bottom, paddingLeft: 16 + marges.left, paddingRight: 16 + marges.right }]}
          >
            <View style={s.fenetre} accessibilityViewIsModal>
              <SousTitre>{`Annuler votre commande du ${jourMois(aAnnuler.commande.vendredi)}${INSEC}?`}</SousTitre>
              <Bouton titre={envoi ? 'Envoi…' : 'Annuler la commande'} inactif={envoi} onPress={confirmer} />
              <Bouton titre="La garder" secondaire inactif={envoi} ref={garder} onPress={() => setAAnnuler(null)} />
            </View>
          </ScrollView>
        </Modal>
      ) : null}
    </View>
  );
}

const s = StyleSheet.create({
  bloc: { gap: 16 },
  carte: { gap: 8, padding: 16, borderRadius: 18, backgroundColor: C.surface, borderWidth: 1, borderColor: C.filet },
  bandeau: { gap: 8, padding: 16, borderRadius: 18, backgroundColor: C.pale },
  voile: { flex: 1, backgroundColor: 'rgba(34,38,28,0.6)' },
  centre: { flexGrow: 1, justifyContent: 'center', alignItems: 'center' },
  fenetre: { width: '100%', maxWidth: 420, gap: 12, padding: 24, borderRadius: 18, backgroundColor: C.fond },
});
