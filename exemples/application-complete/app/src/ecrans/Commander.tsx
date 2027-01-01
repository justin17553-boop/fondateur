import { useCallback, useEffect, useRef, useState } from 'react';
import {
  AccessibilityInfo, AppState, Image, Keyboard, Platform, Pressable, ScrollView, StyleSheet, TextInput, View, useWindowDimensions,
} from 'react-native';
import { envoyerCommande, lireSemaine, type Envoi, type Semaine } from '../api';
import { nouvelleCle } from '../cle';
import { ajouterJeton } from '../jetons';
import {
  ORDRE_CHAMPS, bandeauSemaine, jourMois, jourMoisDe, phraseRestants, phraseTropPeu, typo, validerSaisie,
  type Champ, type Erreurs, type Saisie,
} from '../regles';
import { C, E, R } from '../theme';
import { Alerte, Bandeau, Bouton, Casier, ChampTexte, Erreur, Pied, Titre, Txt, WEB, styles, web } from '../ui';
import type { VueRN, ChampRN, DefileRN, TexteRN } from '../ui';

const VIDE: Saisie = { petits: 0, grands: 0, lieu: null, prenom: '', telephone: '' };

export type Confirmation = { prenom: string; dejaRecue: boolean; nonGardee: boolean; annulee: boolean };

type Probleme = { genre: 'reseau' | 'autre'; texte: string } | { genre: 'passager'; texte: string } | null;

export function Commander({ actif, onConfirmee }: { actif: boolean; onConfirmee: (c: Confirmation) => void }) {
  const [semaine, setSemaine] = useState<Semaine | null>(null);
  const [horsLigne, setHorsLigne] = useState(false);
  const [chargement, setChargement] = useState(false);
  const [saisie, setSaisie] = useState<Saisie>(VIDE);
  const [erreurs, setErreurs] = useState<Erreurs>({});
  const [probleme, setProbleme] = useState<Probleme>(null);
  const [changement, setChangement] = useState<{ limite: boolean } | null>(null);
  const [envoi, setEnvoi] = useState(false);

  const [manque, setManque] = useState(false); // « complet » reçu à l'envoi, il reste des paniers
  const aMontrer = useRef(false); // le résultat d'un envoi doit être amené sous les yeux
  const avis = useRef<VueRN>(null);
  const titreComplet = useRef<TexteRN>(null);

  const cle = useRef(nouvelleCle());
  const enCours = useRef(false);
  const perdu = useRef<string | null>(null); // saisie dont la réponse n'est jamais arrivée
  const vue = useRef<Semaine | null>(null);
  const saisieRef = useRef(saisie);
  saisieRef.current = saisie;

  const charger = useCallback(async () => {
    setChargement(true);
    const r = await lireSemaine();
    setChargement(false);
    if (!r.ok) {
      setHorsLigne(true);
      return;
    }
    setHorsLigne(false);
    const avant = vue.current;
    const s = saisieRef.current;
    const commencee = s.petits + s.grands > 0 || s.lieu !== null || s.prenom !== '' || s.telephone !== '';
    // La date a changé sous les yeux de quelqu'un qui remplit le formulaire : il doit la confirmer.
    if (avant && avant.vendredi !== r.corps.vendredi && commencee) {
      setChangement({ limite: Date.now() >= Date.parse(avant.limite) });
    }
    vue.current = r.corps;
    setSemaine(r.corps);
  }, []);

  useEffect(() => { if (actif) void charger(); }, [actif, charger]);
  useEffect(() => {
    const s = AppState.addEventListener('change', (e) => { if (e === 'active') void charger(); });
    return () => s.remove();
  }, [charger]);

  const defile = useRef<DefileRN>(null);
  const contenu = useRef<VueRN>(null);
  const ancres = { petits: useRef<VueRN>(null), lieu: useRef<VueRN>(null), prenom: useRef<VueRN>(null), telephone: useRef<VueRN>(null) };
  const champPrenom = useRef<ChampRN>(null);
  const champTelephone = useRef<ChampRN>(null);
  const boutonAjout = useRef<VueRN>(null);
  const premierLieu = useRef<VueRN>(null);

  function montrer(champ: Champ) {
    const nom = champ === 'grands' ? 'petits' : champ;
    const cible = { petits: boutonAjout, lieu: premierLieu, prenom: champPrenom, telephone: champTelephone }[nom];
    // Après le rendu des messages d'erreur.
    setTimeout(() => {
      if (WEB) {
        (ancres[nom].current as unknown as HTMLElement | null)?.scrollIntoView({ block: 'start' });
        (cible.current as unknown as HTMLElement | null)?.focus({ preventScroll: true });
        return;
      }
      if (contenu.current) {
        ancres[nom].current?.measureLayout(contenu.current, (_x, y) => defile.current?.scrollTo({ y: Math.max(0, y - E.l), animated: false }));
      }
      if (nom === 'prenom') champPrenom.current?.focus();
      if (nom === 'telephone') champTelephone.current?.focus();
    }, 50);
  }

  function changer(partie: Partial<Saisie>) {
    setSaisie((s) => ({ ...s, ...partie }));
    setProbleme(null);
    setManque(false);
    setErreurs((e) => {
      const n = { ...e };
      for (const k of Object.keys(partie) as Champ[]) delete n[k];
      if ('petits' in partie || 'grands' in partie) { delete n.petits; delete n.grands; }
      return n;
    });
  }

  async function commander() {
    const s = vue.current;
    if (enCours.current || !s) return;
    // Après une réponse perdue, ces paniers sont peut-être déjà les nôtres : le serveur tranche.
    const trouvees = validerSaisie(saisie, perdu.current ? s.maxParCommande : s.restants, s.maxParCommande);
    setErreurs(trouvees);
    setProbleme(null);
    setManque(false);
    const premiere = ORDRE_CHAMPS.find((c) => trouvees[c]);
    if (premiere) {
      if (!WEB) AccessibilityInfo.announceForAccessibility(typo(ORDRE_CHAMPS.map((c) => trouvees[c]).filter(Boolean).join(' ')));
      montrer(premiere);
      return;
    }

    const contenuEnvoi = { ...saisie, lieu: saisie.lieu as string, prenom: saisie.prenom.trim() };
    const demande: Envoi = { ...contenuEnvoi, vendredi: s.vendredi, cle: cle.current };
    enCours.current = true;
    setEnvoi(true);
    setChangement(null);
    Keyboard.dismiss();
    const r = await envoyerCommande(demande);
    aMontrer.current = !r.ok;
    if (r.ok) {
      const gardee = await ajouterJeton(r.corps.jeton);
      const differe = r.statut === 200 && perdu.current !== null && perdu.current !== JSON.stringify(contenuEnvoi);
      cle.current = nouvelleCle();
      perdu.current = null;
      setSaisie(VIDE);
      saisieRef.current = VIDE;
      defile.current?.scrollTo({ y: 0, animated: false });
      onConfirmee({ prenom: r.corps.commande.prenom, dejaRecue: differe, nonGardee: !gardee, annulee: r.corps.commande.statut === 'annulee' });
      void charger();
    } else if (r.statut === 0 || r.statut >= 500) {
      // La demande a pu arriver : même clé au prochain essai.
      perdu.current ??= JSON.stringify(contenuEnvoi);
      setProbleme(r.statut === 0
        ? { genre: 'reseau', texte: 'Nous n’avons pas reçu de réponse. Votre saisie est conservée. Réessayez : votre commande ne sera pas enregistrée deux fois.' }
        : { genre: 'autre', texte: r.message ?? 'Un problème est survenu. Réessayez.' });
    } else if (r.erreur === 'semaine_changee') {
      const limite = Date.now() >= Date.parse(s.limite);
      await charger();
      setChangement({ limite });
    } else if (r.erreur === 'complet') {
      await charger();
      setManque(true);
    } else if (r.statut === 429) {
      setProbleme({ genre: 'passager', texte: 'Trop d’essais rapprochés. Patientez un peu, puis réessayez.' });
    } else if (r.statut === 422 && r.champ && (ORDRE_CHAMPS as string[]).includes(r.champ)) {
      aMontrer.current = false;
      setErreurs({ [r.champ]: r.message ?? 'Vérifiez ce champ.' });
      if (!WEB) AccessibilityInfo.announceForAccessibility(typo(r.message ?? 'Vérifiez ce champ.'));
      montrer(r.champ as Champ);
    } else {
      setProbleme({ genre: 'autre', texte: r.message ?? 'Un problème est survenu. Réessayez.' });
    }
    enCours.current = false;
    setEnvoi(false);
  }

  // La barre d'action rejoint le flux quand la place manque (clavier ouvert, texte très agrandi).
  const { fontScale, height } = useWindowDimensions();
  const [clavier, setClavier] = useState(false);
  useEffect(() => {
    if (WEB) {
      const mesurer = () => setClavier(
        (window.visualViewport?.height ?? window.innerHeight) < 520 ||
        parseFloat(getComputedStyle(document.documentElement).fontSize) >= 24,
      );
      mesurer();
      window.visualViewport?.addEventListener('resize', mesurer);
      window.addEventListener('resize', mesurer);
      return () => {
        window.visualViewport?.removeEventListener('resize', mesurer);
        window.removeEventListener('resize', mesurer);
      };
    }
    const a = Keyboard.addListener('keyboardDidShow', () => setClavier(true));
    const b = Keyboard.addListener('keyboardDidHide', () => setClavier(false));
    return () => { a.remove(); b.remove(); };
  }, []);
  const enFlux = clavier || fontScale > 1.3 || height < 520;

  const total = saisie.petits + saisie.grands;
  const complet = !!semaine && semaine.restants <= 0 && !perdu.current;
  const max = semaine ? Math.min(semaine.maxParCommande, Math.max(0, semaine.restants)) : 0;
  const passage = semaine ? bandeauSemaine(semaine.vendredi, new Date()) : null;
  const stock = semaine && total > semaine.restants && !perdu.current ? phraseTropPeu(semaine.restants)
    : semaine && semaine.restants < semaine.maxParCommande && total >= semaine.restants && total > 0
      ? (semaine.restants === 1 ? 'Il reste 1 panier cette semaine.' : `Il reste ${semaine.restants} paniers cette semaine.`)
      : null;

  const messageManque = manque && semaine && total > semaine.restants && !perdu.current ? phraseTropPeu(semaine.restants) : null;

  // Après un envoi refusé : le message prend le focus et vient à l'écran (ou le titre « Complet »).
  useEffect(() => {
    if (!aMontrer.current || envoi) return;
    if (!complet && !probleme && !changement && !messageManque) return;
    const t = setTimeout(() => {
      aMontrer.current = false;
      const cible = complet ? titreComplet.current : avis.current;
      if (!cible) return;
      if (WEB) {
        const e = cible as unknown as HTMLElement;
        e.focus({ preventScroll: true });
        e.scrollIntoView({ block: 'nearest' });
        return;
      }
      if ((complet || enFlux) && contenu.current) {
        cible.measureLayout(contenu.current, (_x, y) => defile.current?.scrollTo({ y: Math.max(0, y - E.l), animated: false }));
      }
      AccessibilityInfo.sendAccessibilityEvent(cible, 'focus');
    }, 60);
    return () => clearTimeout(t);
  }, [envoi, complet, probleme, changement, messageManque, enFlux]);

  // Tout le résultat d'un envoi s'écrit contre le bouton : jamais caché sous la barre.
  const message = semaine && (changement || probleme || messageManque) ? (
    <View ref={avis} collapsable={false} accessible={!WEB} {...web({ tabIndex: -1 })}>
      {changement ? (
        <Alerte texte={changement.limite
          ? `La limite vient de passer. Le retrait serait le vendredi ${jourMois(semaine.vendredi)}. Vérifiez, puis confirmez.`
          : `La date de retrait a changé. Le retrait serait le vendredi ${jourMois(semaine.vendredi)}. Vérifiez, puis confirmez.`}
        />
      ) : <Alerte texte={probleme?.texte ?? messageManque!} />}
    </View>
  ) : null;

  const barre = semaine && !complet ? (
    <View style={[s.barre, enFlux && s.barreEnFlux]}>
      <View style={s.barreContenu}>
        {message}
        <Txt genre="fort">
          {`Total : ${saisie.petits * semaine.tarifs.petit + saisie.grands * semaine.tarifs.grand} € à payer sur place`}
        </Txt>
        <Bouton
          occupe={envoi}
          onPress={commander}
          libelle={envoi ? 'Envoi en cours…'
            : changement ? `Confirmer pour le ${jourMois(semaine.vendredi)}, avec obligation de paiement`
              : probleme?.genre === 'reseau' || probleme?.genre === 'autre' ? 'Réessayer avec obligation de paiement'
                : 'Commander avec obligation de paiement'}
        />
      </View>
    </View>
  ) : null;

  return (
    <View style={{ flex: 1 }}>
      <ScrollView ref={defile} style={{ flex: 1 }} keyboardShouldPersistTaps="handled">
        <View ref={contenu} style={styles.page} collapsable={false}>
          <View style={s.entete}>
            <Image source={require('../../assets/logo.png')} style={{ width: 40, height: 40 }} alt="" {...web({ 'aria-hidden': true })} />
            <Txt genre="titre3" style={{ flexShrink: 1 }} {...web({ translate: 'no' })}>Les Paniers de Lysande</Txt>
          </View>

          {!semaine && chargement ? (
            <View style={{ gap: E.m }}>
              <Titre>Commander</Titre>
              <Txt {...web({ role: 'status' })}>Chargement de la semaine…</Txt>
              <View style={[s.bloc, { height: 120 }]} />
              <View style={[s.bloc, { height: 64 }]} />
              <View style={[s.bloc, { height: 64 }]} />
            </View>
          ) : null}

          {horsLigne && !chargement ? (
            <View style={{ gap: E.m }}>
              {!semaine ? <Titre>Commander</Titre> : null}
              <Alerte texte="Impossible de joindre le serveur. Vérifiez votre connexion.">
                <Bouton genre="secondaire" libelle="Réessayer" onPress={() => void charger()} />
              </Alerte>
            </View>
          ) : null}

          {semaine ? (
            <>
              <View style={{ gap: E.m }}>
                <Titre>{complet ? 'Commander' : `Retrait vendredi ${jourMois(semaine.vendredi)}`}</Titre>
                {complet ? null : <Txt>{`Commandez jusqu’au mercredi ${jourMoisDe(semaine.limite)} à 20 h.`}</Txt>}
                {passage && !changement && !complet ? (
                  <Bandeau texte={passage === 'limite'
                    ? `La limite de cette semaine est passée. Votre commande sera pour le vendredi ${jourMois(semaine.vendredi)}.`
                    : `Le prochain retrait ouvert à la commande est le vendredi ${jourMois(semaine.vendredi)}.`}
                  />
                ) : null}
                {horsLigne ? null : complet ? <Casier capacite={semaine.capacite} restants={semaine.restants} /> : (
                  <>
                    <Casier capacite={semaine.capacite} restants={semaine.restants} />
                    <Txt genre="fort">{phraseRestants(semaine.restants, semaine.capacite)}</Txt>
                  </>
                )}
              </View>

              {complet ? (
                <View style={{ gap: E.m }}>
                  <Titre ref={titreComplet} niveau={2}>Complet pour ce vendredi</Titre>
                  <Txt>{`Les ${semaine.capacite} paniers sont réservés. Les commandes pour le vendredi suivant ouvrent le mercredi ${jourMoisDe(semaine.limite)} à 20 h.`}</Txt>
                  <Bouton genre="secondaire" libelle="Actualiser" occupe={chargement} onPress={() => void charger()} />
                </View>
              ) : (
                <>
                  <View ref={ancres.petits} collapsable={false} style={{ gap: E.m }}>
                    <Titre niveau={2}>Vos paniers</Titre>
                    {(['petits', 'grands'] as const).map((champ) => {
                      const un = champ === 'petits' ? 'petit' : 'grand';
                      const n = saisie[champ];
                      return (
                        <View key={champ} style={[styles.carte, s.quantite]}>
                          <Txt genre="fort" style={{ flexGrow: 1 }}>{`${un === 'petit' ? 'Petit' : 'Grand'} panier, ${semaine.tarifs[un]} €`}</Txt>
                          <View style={s.pas}>
                            <Pas signe="−" nom={`Retirer un ${un} panier`} inactif={n <= 0} onPress={() => changer({ [champ]: n - 1 })} />
                            <Txt genre="titre2" style={s.nombre} testID={`nombre-${champ}`} accessibilityLiveRegion="polite" {...web({ 'aria-live': 'polite' })}>{String(n)}</Txt>
                            <Pas ref={champ === 'petits' ? boutonAjout : undefined} decrit={erreurs[champ] ? `erreur-${champ}` : undefined} signe="+" nom={`Ajouter un ${un} panier`} inactif={total >= max} onPress={() => changer({ [champ]: n + 1 })} />
                          </View>
                          {erreurs[champ] ? <View style={{ width: '100%' }}><Erreur id={`erreur-${champ}`} texte={erreurs[champ]} alerte /></View> : null}
                        </View>
                      );
                    })}
                    <Txt genre="aide">{`${semaine.maxParCommande} paniers au plus par commande.`}</Txt>
                    {stock && !erreurs.petits && !messageManque ? <Txt>{stock}</Txt> : null}
                  </View>

                  <View ref={ancres.lieu} collapsable={false} style={{ gap: E.m }} accessibilityRole="radiogroup" {...web({ 'aria-labelledby': 'titre-lieu' })}>
                    <Titre niveau={2}><Txt genre="titre2" nativeID="titre-lieu">Lieu de retrait</Txt></Titre>
                    {semaine.lieux.map((l, i) => {
                      const choisi = saisie.lieu === l.id;
                      const choisir = () => changer({ lieu: l.id });
                      return (
                        <Pressable
                          key={l.id}
                          ref={i === 0 ? premierLieu : undefined}
                          accessibilityRole="radio"
                          accessibilityState={{ checked: choisi }}
                          accessibilityLabel={typo(`${l.nom}, ${l.horaire}`)}
                          {...web({
                            'aria-checked': choisi,
                            'aria-describedby': erreurs.lieu ? 'erreur-lieu' : undefined,
                            // Un seul arrêt de tabulation pour le groupe ; les flèches font le reste.
                            tabIndex: choisi || (!semaine.lieux.some((x) => x.id === saisie.lieu) && i === 0) ? 0 : -1,
                            onKeyDown: (e: { key: string; preventDefault: () => void; currentTarget: HTMLElement }) => {
                              if (e.key === ' ') { e.preventDefault(); choisir(); }
                              const sens = ['ArrowDown', 'ArrowRight'].includes(e.key) ? 1 : ['ArrowUp', 'ArrowLeft'].includes(e.key) ? -1 : 0;
                              if (!sens) return;
                              e.preventDefault();
                              const tous = e.currentTarget.parentElement!.querySelectorAll<HTMLElement>('[role="radio"]');
                              const j = (i + sens + tous.length) % tous.length;
                              tous[j]!.focus();
                              changer({ lieu: semaine.lieux[j]!.id });
                            },
                          })}
                          onPress={choisir}
                          style={[styles.carte, s.lieu, choisi && s.lieuChoisi]}
                        >
                          <Txt genre="titre3" style={{ width: 24, color: C.vert }} accessibilityElementsHidden importantForAccessibility="no" {...web({ 'aria-hidden': true })}>{choisi ? '✓' : '○'}</Txt>
                          <Txt style={{ flexShrink: 1 }}>{`${l.nom}, ${l.horaire}`}</Txt>
                        </Pressable>
                      );
                    })}
                    <Erreur id="erreur-lieu" texte={erreurs.lieu} alerte />
                  </View>

                  <View style={{ gap: E.l }}>
                    <Titre niveau={2}>Vos coordonnées</Titre>
                    <View ref={ancres.prenom} collapsable={false}>
                      <ChampTexte
                        ref={champPrenom} id="prenom" etiquette="Prénom" erreur={erreurs.prenom}
                        value={saisie.prenom} onChangeText={(prenom) => changer({ prenom })}
                        autoComplete="given-name" textContentType="givenName" autoCorrect={false} spellCheck={false}
                        autoCapitalize="words" maxLength={40} returnKeyType="next" enterKeyHint="next"
                        submitBehavior="submit" onSubmitEditing={() => champTelephone.current?.focus()}
                      />
                    </View>
                    <View ref={ancres.telephone} collapsable={false}>
                      <ChampTexte
                        ref={champTelephone} id="telephone" etiquette="Téléphone" erreur={erreurs.telephone}
                        aide={`Pour vous prévenir en cas d’imprévu et limiter à ${semaine.maxParCommande} paniers par numéro.`}
                        value={saisie.telephone} onChangeText={(telephone) => changer({ telephone })}
                        autoComplete="tel" textContentType="telephoneNumber" inputMode="tel"
                        keyboardType={Platform.OS === 'web' ? undefined : 'phone-pad'} maxLength={25}
                        returnKeyType="send" enterKeyHint="send" onSubmitEditing={() => void commander()}
                      />
                    </View>
                  </View>
                </>
              )}
            </>
          ) : null}

          {enFlux ? barre : null}
          <Pied />
        </View>
      </ScrollView>
      {enFlux ? null : barre}
    </View>
  );
}

const Pas = ({ signe, nom, inactif, onPress, ref, decrit }: {
  decrit?: string; signe: string; nom: string; inactif: boolean; onPress: () => void; ref?: React.Ref<VueRN>;
}) => (
  <Pressable
    ref={ref}
    accessibilityRole="button"
    accessibilityLabel={typo(nom)}
    accessibilityState={{ disabled: inactif }}
    {...web({ 'aria-disabled': inactif, 'aria-describedby': decrit })}
    onPress={() => { if (!inactif) onPress(); }}
    style={({ pressed }) => [s.signe, inactif ? s.signeInactif : pressed && { backgroundColor: C.fane }]}
  >
    <Txt genre="titre2" style={{ color: inactif ? C.encreDouce : C.vert }}>{signe}</Txt>
  </Pressable>
);

const s = StyleSheet.create({
  entete: { flexDirection: 'row', alignItems: 'center', gap: E.m },
  bloc: { backgroundColor: C.inactif, borderRadius: R.carte },
  quantite: { flexDirection: 'row', flexWrap: 'wrap', alignItems: 'center', justifyContent: 'space-between', gap: E.m },
  pas: { flexDirection: 'row', alignItems: 'center', gap: E.s },
  nombre: { minWidth: 32, textAlign: 'center' },
  signe: {
    minWidth: 48, minHeight: 48, borderRadius: R.champ, borderWidth: 1.5, borderColor: C.vert,
    backgroundColor: C.surface, alignItems: 'center', justifyContent: 'center',
  },
  signeInactif: { backgroundColor: C.inactif, borderColor: C.inactif },
  lieu: { flexDirection: 'row', alignItems: 'center', gap: E.s, minHeight: 56, borderWidth: 2 },
  lieuChoisi: { backgroundColor: C.fane, borderColor: C.vert },
  barre: { backgroundColor: C.surface, borderTopWidth: 1.5, borderTopColor: C.ligne, paddingHorizontal: E.l, paddingVertical: E.m },
  barreEnFlux: { borderTopWidth: 0, borderRadius: R.carte },
  barreContenu: { width: '100%', maxWidth: 528, alignSelf: 'center', gap: E.s },
});
