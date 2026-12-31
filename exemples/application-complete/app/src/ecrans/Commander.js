import { useEffect, useRef, useState } from 'react';
import { AccessibilityInfo, Platform, Pressable, StyleSheet, Text, TextInput, View } from 'react-native';
import { C, T } from '../ui/theme';
import { Appui, Bouton, Erreur, LienPage, Message, SousTitre, Titre, annoncer, cache, web } from '../ui/composants';
import { Plaque } from '../ui/Plaque';
import { dateLongue, euros, heure, jourSeul, lieuEtHoraires, limite, INSEC } from '../logique/format.mjs';
import { MESSAGES_CHAMP, PRENOM_MAX, erreursDe, etatQuantites, totalCentimes } from '../logique/saisie.mjs';
import { BOUTON_COMMANDER } from '../logique/textes.mjs';
import { commander } from '../logique/parcours.mjs';

const TAILLES = [['petit', 'Petit panier', 'petit panier'], ['grand', 'Grand panier', 'grand panier']];

function Quantite({ nom, parle, prix, valeur, peutAjouter, onChange, refPlus, decrit }) {
  const changer = (n) => {
    onChange(n);
    if (Platform.OS === 'ios') AccessibilityInfo.announceForAccessibility(`${nom}${INSEC}: ${n}`);
  };
  const rond = (signe, actif, label, onPress, ref) => (
    <Appui
      ref={ref}
      role="button"
      aria-label={label}
      inactif={!actif}
      aria-describedby={decrit}
      onPress={onPress}
      style={({ pressed, hovered }) => [s.rond, hovered && actif && s.survol, pressed && actif && s.survol, !actif && s.rondInactif]}
    >
      <Text style={[s.signe, !actif && { color: C.doux }]} aria-hidden>{signe}</Text>
    </Appui>
  );
  return (
    <View style={s.ligne}>
      <Text style={[T.texte, T.chiffres, s.nomPanier]}>{`${nom}, ${euros(prix)}`}</Text>
      <View style={s.compteur}>
        {rond('−', valeur > 0, `Retirer un ${parle}`, () => changer(valeur - 1))}
        {web ? (
          <>
            <Text aria-hidden style={[T.fort, T.chiffres, s.valeur]}>{valeur}</Text>
            <Text aria-live="polite" style={cache}>{`${nom}${INSEC}: ${valeur}`}</Text>
          </>
        ) : (
          <Text accessibilityLabel={`${nom}${INSEC}: ${valeur}`} accessibilityLiveRegion="polite" style={[T.fort, T.chiffres, s.valeur]}>{valeur}</Text>
        )}
        {rond('+', peutAjouter, `Ajouter un ${parle}`, () => changer(valeur + 1), refPlus)}
      </View>
    </View>
  );
}

function Lieux({ lieux, choisi, onChoisir, refPremier, erreur }) {
  const refs = useRef([]);
  const touche = (i) => (e) => {
    const pas = { ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1 }[e.key];
    if (!pas && e.key !== ' ') return;
    e.preventDefault();
    const j = pas ? (i + pas + lieux.length) % lieux.length : i;
    onChoisir(lieux[j].id);
    refs.current[j]?.focus();
  };
  return (
    <View role="radiogroup" aria-label="Lieu de retrait" aria-describedby={erreur ? 'erreur-lieu' : undefined} style={s.groupe}>
      {lieux.map((lieu, i) => {
        const coche = choisi === lieu.id;
        const tabulable = choisi ? coche : i === 0;
        return (
          <Pressable
            key={lieu.id}
            ref={(r) => { refs.current[i] = r; if (i === 0) refPremier.current = r; }}
            role="radio"
            aria-checked={coche}
            aria-label={`${lieu.nom}, ${heure(lieu.debut)} à ${heure(lieu.fin)}`}
            onPress={() => onChoisir(lieu.id)}
            {...(web ? { onKeyDown: touche(i), tabIndex: tabulable ? 0 : -1 } : {})}
            style={({ hovered, pressed }) => [s.carteLieu, coche && s.carteChoisie, !coche && (hovered || pressed) && s.survol]}
          >
            <Text style={[T.texte, s.nomLieu]}>{`${lieu.nom} · ${heure(lieu.debut)} à ${heure(lieu.fin)}`}</Text>
            <Text aria-hidden style={[T.fort, s.coche]}>{coche ? '✓' : ''}</Text>
          </Pressable>
        );
      })}
    </View>
  );
}

function Champ({ id, label, aide, erreur, refChamp, ...props }) {
  const [focus, setFocus] = useState(false);
  const decrit = [aide && `aide-${id}`, erreur && `erreur-${id}`].filter(Boolean).join(' ');
  return (
    <View style={s.champ}>
      <Text nativeID={`label-${id}`} style={T.fort} onPress={() => refChamp.current?.focus()} {...(web ? {} : { accessible: false })}>{label}</Text>
      <TextInput
        ref={refChamp}
        nativeID={id}
        aria-label={label}
        aria-invalid={erreur ? true : undefined}
        aria-describedby={decrit || undefined}
        accessibilityHint={[aide, erreur].filter(Boolean).join(' ') || undefined}
        onFocus={() => setFocus(true)}
        onBlur={() => setFocus(false)}
        style={[T.texte, s.saisie, focus && s.saisieFocus, erreur && s.saisieErreur]}
        {...props}
      />
      {aide ? <Text nativeID={`aide-${id}`} style={T.petit}>{aide}</Text> : null}
      <Erreur id={`erreur-${id}`}>{erreur}</Erreur>
    </View>
  );
}

/** Remplace le bouton « Commander » : au clavier, le focus perdu avec lui revient sur le nouveau. */
function DateDepassee({ vendredi, envoi, envoyer }) {
  const bouton = useRef(null);
  useEffect(() => {
    if (web && (!document.activeElement || document.activeElement === document.body)) bouton.current?.focus();
  }, []);
  return (
    <View style={s.encadre}>
      <Message role="alert" style={T.texte}>{`La limite de mercredi 20${INSEC}h est passée. Votre commande serait pour le ${dateLongue(vendredi)}. Rien n’est encore enregistré.`}</Message>
      <Bouton ref={bouton} titre={envoi ? 'Envoi…' : `Commander pour le ${jourSeul(vendredi)} avec obligation de paiement`} inactif={envoi} onPress={envoyer} />
    </View>
  );
}

export function Commander({ app, focaliser, allerA }) {
  const { semaine, saisie, setSaisie, vendrediVu, setVendrediVu, enAttente, setEnAttente, recharger } = app;
  const [erreurs, setErreurs] = useState({});
  const [message, setMessage] = useState(null);
  const [suite, setSuite] = useState(null);
  const [envoi, setEnvoi] = useState(false);
  const enCours = useRef(false);
  const refs = { paniers: useRef(null), lieu: useRef(null), prenom: useRef(null), telephone: useRef(null) };
  const positions = useRef({});
  const origine = useRef(0);
  const place = (nom) => (e) => { positions.current[nom] = e.nativeEvent.layout.y; };

  if (semaine.etat !== 'ok') {
    return (
      <View style={s.bloc}>
        <Titre focaliser={focaliser}>Commander</Titre>
        {semaine.etat === 'chargement' ? <Text role="status" style={T.texte}>Chargement de la semaine…</Text> : (
          <>
            <Message role="alert" style={T.texte}>Impossible de charger la semaine. Vérifiez votre connexion.</Message>
            <Bouton titre="Réessayer" secondaire onPress={recharger} />
          </>
        )}
        <Plaque />
      </View>
    );
  }

  const d = semaine.donnees;
  const lim = limite(d.limite);
  const V = dateLongue(d.vendredi);
  const total = saisie.petit + saisie.grand;
  const ferme = d.complet && !enAttente;
  const dateChangee = !ferme && vendrediVu && vendrediVu !== d.vendredi;
  const q = etatQuantites(total, d, enAttente);
  const montant = totalCentimes(saisie, d.prixCentimes);
  const lieu = d.lieux.find((l) => l.id === saisie.lieu);

  const modifier = (champ, valeur) => {
    setSaisie((avant) => ({ ...avant, [champ]: valeur }));
    const cle = champ === 'petit' || champ === 'grand' ? 'paniers' : champ;
    if (cle === 'paniers') setMessage(null);
    if (erreurs[cle]) setErreurs(({ [cle]: _, ...autres }) => autres);
  };

  function montrer(champ, texte) {
    refs[champ].current?.focus();
    annoncer(texte);
    // Sur téléphone, le focus ne fait défiler que vers un champ de texte.
    if (!web) allerA(origine.current + (positions.current[champ] ?? 0) - 16);
  }

  async function envoyer() {
    if (enCours.current) return;
    const fautes = erreursDe(saisie);
    setErreurs(fautes);
    setMessage(null);
    setSuite(null);
    const premier = Object.keys(fautes)[0];
    if (premier) return montrer(premier, fautes[premier]);
    enCours.current = true;
    setEnvoi(true);
    setVendrediVu(d.vendredi);
    try {
      const r = await commander(app, { saisie, semaine: d });
      setEnAttente(r.issue === 'sans_reponse');
      if (r.issue === 'confirmee' || r.issue === 'annulee') return app.commandeRecue(r);
      if (r.issue === 'champ') {
        setErreurs({ [r.champ]: MESSAGES_CHAMP[r.champ] });
        return montrer(r.champ, MESSAGES_CHAMP[r.champ]);
      }
      setMessage(r.message ?? null);
      setSuite(r.suite ?? null);
      // La commande retrouvée rejoint « Ma commande » ; la saisie reste.
      if (r.issue === 'ancienne') app.actualiserCommandes().catch(() => {});
      if (r.issue !== 'sans_reponse') recharger();
    } catch {
      setMessage('La commande n’a pas pu partir. Réessayez.');
      setSuite(null);
    } finally {
      enCours.current = false;
      setEnvoi(false);
    }
  }

  // Hors du formulaire aussi : en semaine complète, il disparaît mais le message doit rester lu.
  const texteRefus = message && `! ${message}${suite && !ferme ? ` ${suite}` : ''}`;
  const refus = (
    <View role="alert" style={message ? s.refus : null}>
      {message ? <Message style={[T.texte, { color: C.erreur }]}>{texteRefus}</Message> : null}
    </View>
  );

  return (
    <View style={s.bloc} onLayout={(e) => { origine.current = e.nativeEvent.layout.y; }}>
      <Titre focaliser={focaliser}>{`Retrait ${V}`}</Titre>
      {ferme ? (
        <Text style={T.texte}>{`Complet pour ${V}. Les commandes pour le ${jourSeul(d.vendrediSuivant)} ouvrent ${lim.court} à ${lim.heure}.`}</Text>
      ) : (
        <Text style={T.texte}>{`Commandez avant ${lim.date} à ${lim.heure}. Paiement sur place.`}</Text>
      )}
      <Plaque capacite={d.capacite} restants={d.restants} choisies={ferme ? 0 : total} />
      {ferme ? (
        <>
          {refus}
          <Bouton titre="Actualiser" secondaire onPress={recharger} />
        </>
      ) : (
        <>
          <View style={s.section} onLayout={place('paniers')}>
            <SousTitre>Vos paniers</SousTitre>
            {TAILLES.map(([champ, nom, parle]) => (
              <Quantite
                key={champ} nom={nom} parle={parle} prix={d.prixCentimes[champ]} valeur={saisie[champ]}
                peutAjouter={q.ajout} onChange={(n) => modifier(champ, n)}
                refPlus={champ === 'petit' ? refs.paniers : undefined}
                decrit={erreurs.paniers ? 'erreur-paniers' : q.raison ? 'raison-quantite' : undefined}
              />
            ))}
            {q.raison ? <Message nativeID="raison-quantite" role="status" style={T.petit}>{q.raison}</Message> : null}
            <Erreur id="erreur-paniers">{erreurs.paniers}</Erreur>
          </View>

          <View style={s.section} onLayout={place('lieu')}>
            <SousTitre>Lieu de retrait</SousTitre>
            <Lieux lieux={d.lieux} choisi={saisie.lieu} onChoisir={(id) => modifier('lieu', id)} refPremier={refs.lieu} erreur={erreurs.lieu} />
            <Erreur id="erreur-lieu">{erreurs.lieu}</Erreur>
          </View>

          <View style={s.section} onLayout={place('prenom')}>
            <Champ
              id="prenom" label="Prénom" erreur={erreurs.prenom} refChamp={refs.prenom}
              value={saisie.prenom} onChangeText={(t) => modifier('prenom', t)}
              autoComplete="given-name" textContentType="givenName" maxLength={PRENOM_MAX} spellCheck={false} autoCorrect={false}
              enterKeyHint="next" submitBehavior="submit" onSubmitEditing={() => refs.telephone.current?.focus()}
            />
          </View>
          <View style={s.section} onLayout={place('telephone')}>
            <Champ
              id="telephone" label="Téléphone" aide={`Exemple${INSEC}: 06${INSEC}00${INSEC}00${INSEC}00${INSEC}00`} erreur={erreurs.telephone} refChamp={refs.telephone}
              value={saisie.telephone} onChangeText={(t) => modifier('telephone', t)}
              inputMode="tel" autoComplete="tel" textContentType="telephoneNumber" maxLength={30}
              enterKeyHint="done" onSubmitEditing={envoyer}
            />
            <Text style={T.petit}>
              {`Votre prénom et votre téléphone servent à préparer votre commande et à vous prévenir en cas d’imprévu. Ils sont effacés le samedi qui suit le retrait. `}
              <LienPage page="confidentialite" titre="Confidentialité" />
            </Text>
          </View>

          <View style={s.section}>
            <Text style={[T.fort, T.chiffres]}>{`Total${INSEC}: ${euros(montant)} TTC à payer sur place`}</Text>
            <Text style={T.texte}>{`Retrait ${V}${lieu ? `, ${lieuEtHoraires(lieu)}` : ''}.`}</Text>
            <Text style={T.petit}>
              {`Pas de droit de rétractation${INSEC}: produits frais. `}
              <LienPage page="conditions" titre="Conditions de commande" />
            </Text>
            {refus}
            {dateChangee ? (
              <DateDepassee vendredi={d.vendredi} envoi={envoi} envoyer={envoyer} />
            ) : (
              <Bouton titre={envoi ? 'Envoi…' : BOUTON_COMMANDER} inactif={envoi} onPress={envoyer} />
            )}
          </View>
        </>
      )}
    </View>
  );
}

const s = StyleSheet.create({
  bloc: { gap: 16 },
  section: { gap: 8, marginTop: 8 },
  ligne: { flexDirection: 'row', flexWrap: 'wrap', alignItems: 'center', justifyContent: 'space-between', gap: 8, borderBottomWidth: 1, borderBottomColor: C.filet, paddingVertical: 8 },
  nomPanier: { flexGrow: 1, flexShrink: 1 },
  compteur: { flexDirection: 'row', alignItems: 'center', gap: 4 },
  rond: { minWidth: 48, minHeight: 48, borderRadius: 999, borderWidth: 2, borderColor: C.fane, alignItems: 'center', justifyContent: 'center', backgroundColor: C.fond },
  rondInactif: { borderColor: C.pale, backgroundColor: C.pale },
  signe: { ...T.fort, fontSize: 24, lineHeight: 28, color: C.fane },
  valeur: { minWidth: 32, textAlign: 'center' },
  survol: { backgroundColor: C.pale },
  groupe: { gap: 8 },
  carteLieu: { flexDirection: 'row', alignItems: 'center', gap: 8, minHeight: 56, padding: 14, borderRadius: 18, borderWidth: 2, borderColor: C.contour, backgroundColor: C.surface },
  carteChoisie: { borderColor: C.fane, backgroundColor: C.pale },
  nomLieu: { flex: 1 },
  coche: { width: 20, color: C.fane },
  champ: { gap: 4 },
  saisie: { minHeight: 52, paddingVertical: 8, borderWidth: 2, borderColor: C.contour, borderRadius: 12, paddingHorizontal: 12, backgroundColor: C.surface, lineHeight: undefined },
  saisieFocus: { borderColor: C.terre },
  saisieErreur: { borderColor: C.erreur },
  refus: { paddingVertical: 4 },
  encadre: { gap: 12, padding: 16, borderRadius: 18, backgroundColor: C.pale },
});
