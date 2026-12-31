import { forwardRef, useEffect, useImperativeHandle, useRef } from 'react';
import { AccessibilityInfo, Linking, Platform, Pressable, StyleSheet, Text, View } from 'react-native';
import { C, T } from './theme';
import { useMouvementReduit } from './mouvement';
import { adressePage } from '../config';

export const web = Platform.OS === 'web';
export const cache = { position: 'absolute', width: 1, height: 1, overflow: 'hidden', opacity: 0 };

/** Titre de l'écran : il reçoit le focus quand on change d'écran (pas à l'arrivée). */
export function Titre({ children, focaliser }) {
  const ref = useRef(null);
  useEffect(() => {
    if (!focaliser || !ref.current) return;
    if (web) ref.current.focus();
    else AccessibilityInfo.sendAccessibilityEvent(ref.current, 'focus');
  }, []);
  return <Text ref={ref} role="heading" aria-level={1} tabIndex={-1} style={T.h1}>{children}</Text>;
}

/** Android et iOS : `role="alert"` n'y annonce rien, on le dit au lecteur d'écran. Rien sur le web. */
export function annoncer(texte) {
  if (web || !texte) return undefined;
  // Un court délai : la fenêtre qui se ferme ou le focus qui arrive couperaient l'annonce.
  const suite = setTimeout(() => AccessibilityInfo.announceForAccessibilityWithOptions(texte, { queue: true }), 100);
  return () => clearTimeout(suite);
}

/** Un message qui apparaît ou change après coup. `children` : une seule chaîne. */
export function Message({ children, ...props }) {
  useEffect(() => annoncer(children), [children]);
  return <Text {...props}>{children}</Text>;
}

export const SousTitre = ({ children }) => <Text role="heading" aria-level={2} style={T.h2}>{children}</Text>;

/**
 * Pressable qu'on peut dire inactif sans le retirer du clavier. React Native Web écrase
 * `aria-disabled` par sa propre propriété `disabled` : sur le web, l'attribut est posé à la main.
 */
export const Appui = forwardRef(function Appui({ inactif, onPress, ...props }, ref) {
  const noeud = useRef(null);
  useImperativeHandle(ref, () => noeud.current);
  useEffect(() => {
    if (!web) return;
    if (inactif) noeud.current.setAttribute('aria-disabled', 'true');
    else noeud.current.removeAttribute('aria-disabled');
  });
  return (
    <Pressable
      ref={noeud}
      {...(web ? {} : { 'aria-disabled': inactif || undefined })}
      onPress={(e) => { if (!inactif) onPress?.(e); }}
      {...props}
    />
  );
});

/** `inactif` garde le bouton atteignable au clavier : la raison est écrite à côté. */
export const Bouton = forwardRef(function Bouton({ titre, onPress, secondaire, inactif, style, ...reste }, ref) {
  const reduit = useMouvementReduit();
  return (
    <Appui
      ref={ref}
      role="button"
      inactif={inactif}
      onPress={onPress}
      style={({ pressed, hovered }) => [
        s.bouton,
        secondaire ? s.secondaire : s.principal,
        hovered && !inactif && (secondaire ? s.survolSecondaire : s.survolPrincipal),
        inactif && s.inactif,
        pressed && !inactif && !reduit && { transform: [{ scale: 0.98 }] },
        style,
      ]}
      {...reste}
    >
      <Text style={[T.fort, s.libelle, { color: inactif ? C.doux : secondaire ? C.fane : C.surface }]}>{titre}</Text>
    </Appui>
  );
});

/** Lien vers une page du site (ou vers un écran avec `onPress`). Sur le web, un vrai `<a>`. */
export function LienPage({ page, titre, style }) {
  const url = adressePage(page);
  return (
    <Text
      role="link"
      style={[T.petit, s.lien, style]}
      {...(web
        // Nouvel onglet : la saisie en cours n'est pas perdue.
        ? { href: url, hrefAttrs: { target: '_blank', rel: 'noopener' } }
        : { onPress: () => Linking.openURL(url).catch(() => {}) })}
    >
      {titre}
    </Text>
  );
}

export const Pied = () => (
  <View style={s.pied}>
    <LienPage page="confidentialite" titre="Confidentialité" style={s.lienPied} />
    <LienPage page="mentions" titre="Mentions légales" style={s.lienPied} />
    <LienPage page="conditions" titre="Conditions de commande" style={s.lienPied} />
  </View>
);

export const Erreur = ({ id, children }) => (children
  ? <Text nativeID={id} style={[T.petit, s.erreur]}>{`! ${children}`}</Text>
  : null);

const s = StyleSheet.create({
  bouton: { minHeight: 52, borderRadius: 999, paddingHorizontal: 24, paddingVertical: 12, alignItems: 'center', justifyContent: 'center', borderWidth: 2 },
  principal: { backgroundColor: C.radis, borderColor: C.radis },
  secondaire: { backgroundColor: C.fond, borderColor: C.fane },
  survolPrincipal: { backgroundColor: C.radisSurvol, borderColor: C.radisSurvol },
  survolSecondaire: { backgroundColor: C.pale },
  inactif: { backgroundColor: C.pale, borderColor: C.pale },
  libelle: { textAlign: 'center' },
  lien: { color: C.fane, textDecorationLine: 'underline' },
  pied: { flexDirection: 'row', flexWrap: 'wrap', columnGap: 24, marginTop: 32, borderTopWidth: 1, borderTopColor: C.filet, paddingTop: 8 },
  lienPied: { lineHeight: 44, minHeight: 44 },
  erreur: { color: C.erreur },
});
