import { forwardRef, useEffect, useRef, useState, type ComponentRef, type ReactNode } from 'react';
import {
  AccessibilityInfo, Animated, Linking, Platform, Pressable, ScrollView, StyleSheet, Text, TextInput, View,
  type StyleProp, type TextInputProps, type TextProps, type TextStyle, type ViewStyle,
} from 'react-native';
import { BASE } from './api';
import { typo } from './regles';
import { C, E, R, T } from './theme';

export type VueRN = ComponentRef<typeof View>;
export type ChampRN = ComponentRef<typeof TextInput>;
export type DefileRN = ComponentRef<typeof ScrollView>;
export type TexteRN = ComponentRef<typeof Text>;

export const WEB = Platform.OS === 'web';
/** Attributs propres au web, inconnus des types React Native. */
export const web = (attributs: Record<string, unknown>): object => (WEB ? attributs : {});

const lisser = (n: ReactNode): ReactNode =>
  typeof n === 'string' ? typo(n) : Array.isArray(n) ? n.map(lisser) : n;

export const Txt = forwardRef<TexteRN, TextProps & { genre?: keyof typeof T }>(
  ({ genre = 'texte', style, children, ...p }, ref) => (
    <Text ref={ref} style={[T[genre], style]} {...p}>{lisser(children)}</Text>
  ),
);

export const Titre = forwardRef<TexteRN, { niveau?: 1 | 2 | 3; children: ReactNode; style?: StyleProp<TextStyle> }>(
  ({ niveau = 1, children, style }, ref) => (
    <Txt
      ref={ref}
      genre={niveau === 1 ? 'titre1' : niveau === 2 ? 'titre2' : 'titre3'}
      style={style}
      accessibilityRole="header"
      {...web({ 'aria-level': niveau, tabIndex: -1 })}
    >
      {children}
    </Txt>
  ),
);

type BoutonProps = {
  libelle: string; onPress: () => void; genre?: 'principal' | 'secondaire' | 'annuler';
  occupe?: boolean; nom?: string;
};
export const Bouton = forwardRef<VueRN, BoutonProps>(({ libelle, onPress, genre = 'principal', occupe, nom }, ref) => {
  const principal = genre === 'principal';
  const couleur = genre === 'annuler' ? C.erreur : C.vert;
  return (
    <Pressable
      ref={ref}
      accessibilityRole="button"
      accessibilityLabel={nom ?? typo(libelle)}
      accessibilityState={{ busy: !!occupe, disabled: !!occupe }}
      {...web({ 'aria-busy': !!occupe, 'aria-disabled': !!occupe })}
      onPress={() => { if (!occupe) onPress(); }}
      style={(etat) => {
        const survol = (etat as { hovered?: boolean }).hovered;
        return [
          s.bouton,
          principal
            ? { minHeight: 52, backgroundColor: occupe ? C.inactif : etat.pressed ? C.vertAppui : survol ? C.vertSurvol : C.vert }
            : { backgroundColor: etat.pressed || survol ? C.fane : C.surface, borderWidth: 1.5, borderColor: couleur },
        ];
      }}
    >
      <Txt genre="fort" style={{ textAlign: 'center', color: principal ? (occupe ? C.encreDouce : C.surface) : couleur }}>
        {libelle}
      </Txt>
    </Pressable>
  );
});

type ChampProps = TextInputProps & { etiquette: string; erreur?: string; aide?: string; id: string };
export const ChampTexte = forwardRef<ChampRN, ChampProps>(({ etiquette, erreur, aide, id, ...p }, ref) => {
  const [focus, setFocus] = useState(false);
  const interne = useRef<ChampRN | null>(null);
  const decrit = [aide ? `${id}-aide` : '', erreur ? `${id}-erreur` : ''].filter(Boolean).join(' ');
  return (
    <View style={{ gap: E.xs }}>
      <Pressable accessible={false} {...web({ tabIndex: -1 })} onPress={() => interne.current?.focus()}>
        <Txt genre="fort" nativeID={`${id}-etiquette`}>{etiquette}</Txt>
      </Pressable>
      <TextInput
        ref={(n) => {
          interne.current = n;
          if (typeof ref === 'function') ref(n); else if (ref) ref.current = n;
        }}
        nativeID={id}
        accessibilityLabel={etiquette}
        accessibilityHint={typo([erreur, aide].filter(Boolean).join(' '))}
        {...web({ 'aria-describedby': decrit || undefined, 'aria-invalid': !!erreur })}
        {...p}
        onFocus={() => setFocus(true)}
        onBlur={() => setFocus(false)}
        style={[
          T.texte, s.champ,
          focus && !WEB && { borderColor: C.betterave, borderWidth: 2 },
          erreur ? { borderColor: C.erreur, borderWidth: 2 } : null,
        ]}
      />
      {aide ? <Txt genre="aide" nativeID={`${id}-aide`}>{aide}</Txt> : null}
      <Erreur id={`${id}-erreur`} texte={erreur} />
    </View>
  );
});

export function Erreur({ texte, id, alerte }: { texte?: string; id?: string; alerte?: boolean }) {
  if (!texte) return null;
  return <Txt nativeID={id} style={{ color: C.erreur }} {...web(alerte ? { role: 'alert' } : {})}>{`Erreur : ${texte}`}</Txt>;
}

/** Fondu de 180 ms pour signaler un changement, sauf si l'on demande moins d'animations. */
export function Fondu({ signal, children }: { signal: unknown; children: ReactNode }) {
  const opacite = useRef(new Animated.Value(1)).current;
  useEffect(() => {
    let vivant = true;
    AccessibilityInfo.isReduceMotionEnabled().then((reduit) => {
      if (!vivant || reduit) return;
      opacite.setValue(0.3);
      Animated.timing(opacite, { toValue: 1, duration: 180, useNativeDriver: !WEB }).start();
    });
    return () => { vivant = false; };
  }, [signal, opacite]);
  return <Animated.View style={{ opacity: opacite }}>{children}</Animated.View>;
}

export function Bandeau({ texte }: { texte: string }) {
  useEffect(() => { if (Platform.OS === 'ios') AccessibilityInfo.announceForAccessibility(texte); }, [texte]);
  return (
    <View style={s.bandeau} {...web({ role: 'status' })} accessibilityLiveRegion="polite">
      <Txt>{texte}</Txt>
    </View>
  );
}

export function Alerte({ texte, children }: { texte: string; children?: ReactNode }) {
  useEffect(() => { if (Platform.OS === 'ios') AccessibilityInfo.announceForAccessibility(texte); }, [texte]);
  return (
    <View style={s.alerte}>
      <View accessible accessibilityRole="alert" accessibilityLiveRegion="assertive" {...web({ role: 'alert' })}><Txt>{texte}</Txt></View>
      {children}
    </View>
  );
}

export function Casier({ capacite, restants }: { capacite: number; restants: number }) {
  const prises = Math.max(0, Math.min(capacite, capacite - restants));
  return (
    <Fondu signal={prises}>
      <View style={s.casier} aria-hidden accessibilityElementsHidden importantForAccessibility="no-hide-descendants" testID="casier">
        {Array.from({ length: Math.ceil(capacite / 10) }, (_, rang) => (
          <View key={rang} style={s.rang}>
            {Array.from({ length: 10 }, (_, col) => {
              const i = rang * 10 + col;
              return (
                <View
                  key={col}
                  testID={i >= capacite ? undefined : i < prises ? 'case-prise' : 'case-libre'}
                  style={[s.case, i >= capacite ? { opacity: 0 } : i < prises ? s.prise : s.libre]}
                />
              );
            })}
          </View>
        ))}
      </View>
    </Fondu>
  );
}

/** Lien vers une page du site. Sur le web, un vrai <a> ; en natif, le navigateur du téléphone. */
export function LienSite({ libelle, page }: { libelle: string; page: 'confidentialite' | 'assistance' | 'mentions' }) {
  const [echec, setEchec] = useState(false);
  const url = `${BASE}/${page}.html`;
  return (
    <View>
      <Pressable
        accessibilityRole="link"
        style={s.lien}
        {...web({ href: url, hrefAttrs: { target: '_blank', rel: 'noopener' } })}
        onPress={() => { if (!WEB) Linking.openURL(url).then(() => setEchec(false), () => setEchec(true)); }}
      >
        <Txt style={s.lienTexte}>{libelle}</Txt>
      </Pressable>
      {echec ? <Erreur texte="Impossible d’ouvrir cette page." /> : null}
    </View>
  );
}

export function Pied() {
  return (
    <View style={s.pied}>
      <LienSite libelle="Confidentialité" page="confidentialite" />
      <LienSite libelle="Assistance" page="assistance" />
      <LienSite libelle="Mentions légales" page="mentions" />
    </View>
  );
}

export const styles = StyleSheet.create({
  page: { width: '100%', maxWidth: 560, alignSelf: 'center', padding: E.l, gap: E.xl } as ViewStyle,
  carte: { backgroundColor: C.surface, borderRadius: R.carte, borderWidth: 1.5, borderColor: C.ligne, padding: E.l, gap: E.s },
});

const s = StyleSheet.create({
  bouton: { minHeight: 48, borderRadius: R.champ, paddingHorizontal: E.l, paddingVertical: E.s, alignItems: 'center', justifyContent: 'center' },
  champ: {
    minHeight: 48, borderRadius: R.champ, borderWidth: 1.5, borderColor: C.ligne,
    backgroundColor: C.surface, paddingHorizontal: E.m, paddingVertical: E.s, lineHeight: undefined,
  },
  bandeau: { backgroundColor: C.fane, borderLeftWidth: 4, borderLeftColor: C.vert, borderRadius: R.champ, padding: E.m },
  alerte: { backgroundColor: C.surface, borderWidth: 1.5, borderColor: C.erreur, borderRadius: R.champ, padding: E.m, gap: E.m },
  casier: { width: '100%', maxWidth: 320, gap: E.xs },
  rang: { flexDirection: 'row', gap: E.xs },
  case: { flex: 1, aspectRatio: 1, borderRadius: R.case, borderWidth: 1.5 },
  prise: { backgroundColor: C.betterave, borderColor: C.betterave },
  libre: { backgroundColor: C.surface, borderColor: C.ligne },
  lien: { minHeight: 44, justifyContent: 'center', paddingHorizontal: E.xs },
  lienTexte: { color: C.vert, textDecorationLine: 'underline' },
  pied: { flexDirection: 'row', flexWrap: 'wrap', columnGap: E.xl, justifyContent: 'center' },
});
