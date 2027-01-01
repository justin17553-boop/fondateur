import { useCallback, useEffect, useState } from 'react';
import { Image, KeyboardAvoidingView, Pressable, StyleSheet, View } from 'react-native';
import { StatusBar } from 'expo-status-bar';
import { SafeAreaProvider, useSafeAreaInsets } from 'react-native-safe-area-context';
import { Commander, type Confirmation } from './src/ecrans/Commander';
import { MaCommande } from './src/ecrans/MaCommande';
import { adresseDe, useVue, type Vue } from './src/nav';
import { C, E, R } from './src/theme';
import { Txt, WEB, web } from './src/ui';

const ONGLETS: { vue: Vue; libelle: string; icone: number }[] = [
  { vue: 'commander', libelle: 'Commander', icone: require('./assets/onglet-panier.png') },
  { vue: 'commande', libelle: 'Ma commande', icone: require('./assets/onglet-commande.png') },
];

// Dans la barre, le texte grandit avec le réglage du navigateur sans déborder de son onglet.
const LIBELLE_WEB = WEB ? ({ fontSize: 'min(0.9375rem, 5.5vw)', lineHeight: '1.3' } as object) : null;

function Application() {
  const marges = useSafeAreaInsets();
  const [vue, aller] = useVue();
  const [confirmation, setConfirmation] = useState<Confirmation | null>(null);

  const confirmee = useCallback((c: Confirmation) => { setConfirmation(c); aller('commande'); }, [aller]);
  const quitter = useCallback(() => setConfirmation(null), []);
  useEffect(() => { if (vue !== 'commande') quitter(); }, [vue, quitter]);

  useEffect(() => {
    if (!WEB) return;
    document.title = `${vue === 'commande' ? 'Ma commande' : 'Commander'} · Les Paniers de Lysande`;
  }, [vue]);
  useEffect(() => {
    if (!WEB) return;
    const style = document.createElement('style');
    style.textContent = `:focus-visible{outline:3px solid ${C.betterave}!important;outline-offset:2px}
      h1[tabindex="-1"]:focus,h2[tabindex="-1"]:focus{outline-offset:4px}
      input,textarea{font-size:max(16px,1rem)}
      [role="button"],[role="radio"],[role="link"],a{-webkit-user-select:none;user-select:none;touch-action:manipulation}`;
    document.head.appendChild(style);
    return () => style.remove();
  }, []);

  return (
    <KeyboardAvoidingView style={[s.fond, { paddingTop: marges.top, paddingLeft: marges.left, paddingRight: marges.right }]} behavior="padding" enabled={!WEB}>
      <StatusBar style="dark" />
      {ONGLETS.map(({ vue: v }) => (
        <View key={v} style={[{ flex: 1 }, v !== vue && { display: 'none' }]} {...web({ role: v === vue ? 'main' : undefined })}>
          {v === 'commander'
            ? <Commander actif={vue === v} onConfirmee={confirmee} />
            : <MaCommande actif={vue === v} confirmation={confirmation} onQuitter={quitter} onCommander={() => aller('commander')} />}
        </View>
      ))}
      <View style={[s.barre, { paddingBottom: marges.bottom + E.xs }]} {...web({ role: 'navigation' })}>
        <View style={s.onglets}>
          {ONGLETS.map((o) => {
            const actif = o.vue === vue;
            return (
              <Pressable
                key={o.vue}
                accessibilityRole="link"
                accessibilityState={{ selected: actif }}
                {...web({ href: adresseDe(o.vue), 'aria-current': actif ? 'page' : undefined })}
                onPress={(e) => {
                  // Sur le web, un clic avec touche de contrôle ouvre un autre onglet, comme tout lien.
                  const clic = e as unknown as { metaKey?: boolean; ctrlKey?: boolean; shiftKey?: boolean; preventDefault?: () => void };
                  if (WEB && (clic.metaKey || clic.ctrlKey || clic.shiftKey)) return;
                  clic.preventDefault?.();
                  aller(o.vue);
                }}
                style={[s.onglet, actif && s.ongletActif]}
              >
                <Image source={o.icone} tintColor={C.encre} style={{ width: 24, height: 24 }} alt="" {...web({ 'aria-hidden': true })} />
                <Txt
                  genre="aide"
                  maxFontSizeMultiplier={1.4}
                  style={[{ color: C.encre, fontWeight: actif ? '700' : '400', textAlign: 'center' }, LIBELLE_WEB]}
                >{o.libelle}</Txt>
              </Pressable>
            );
          })}
        </View>
      </View>
    </KeyboardAvoidingView>
  );
}

export default function App() {
  return (
    <SafeAreaProvider style={{ backgroundColor: C.fond }}>
      <Application />
    </SafeAreaProvider>
  );
}

const s = StyleSheet.create({
  fond: { flex: 1, backgroundColor: C.fond },
  barre: { backgroundColor: C.surface, borderTopWidth: 1.5, borderTopColor: C.ligne, paddingTop: E.xs, paddingHorizontal: E.s },
  onglets: { flexDirection: 'row', gap: E.s, width: '100%', maxWidth: 560, alignSelf: 'center' },
  // Fond dès le départ : sur Android, sinon les coins de l'onglet activé se perdent.
  onglet: { flex: 1, minHeight: 56, alignItems: 'center', justifyContent: 'center', borderRadius: R.champ, backgroundColor: C.surface, borderTopWidth: 3, borderTopColor: C.surface },
  ongletActif: { backgroundColor: C.fane, borderTopColor: C.vert },
});
