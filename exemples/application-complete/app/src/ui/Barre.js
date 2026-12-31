import { useEffect, useState } from 'react';
import { Keyboard, Pressable, StyleSheet, Text, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { C, T } from './theme';
import { web } from './composants';

export const ONGLETS = [
  { id: 'commander', titre: 'Commander', chemin: '/app/' },
  { id: 'ma-commande', titre: 'Ma commande', chemin: '/app/ma-commande' },
];

function useClavierOuvert() {
  const [ouvert, setOuvert] = useState(false);
  useEffect(() => {
    if (web) {
      if (!window.matchMedia('(pointer: coarse)').matches) return undefined;
      const suivre = () => setTimeout(() => setOuvert(document.activeElement?.tagName === 'INPUT'), 0);
      document.addEventListener('focusin', suivre);
      document.addEventListener('focusout', suivre);
      return () => { document.removeEventListener('focusin', suivre); document.removeEventListener('focusout', suivre); };
    }
    const abonnements = [
      Keyboard.addListener('keyboardDidShow', () => setOuvert(true)),
      Keyboard.addListener('keyboardDidHide', () => setOuvert(false)),
    ];
    return () => abonnements.forEach((a) => a.remove());
  }, []);
  return ouvert;
}

export function Barre({ actif, aller }) {
  const marges = useSafeAreaInsets();
  if (useClavierOuvert()) return null;
  return (
    <View role={web ? 'navigation' : 'tablist'} aria-label={web ? 'Écrans' : undefined} style={[s.barre, { paddingBottom: marges.bottom, paddingLeft: marges.left, paddingRight: marges.right }]}>
      <View style={s.rang}>
        {ONGLETS.map((o) => {
          const courant = o.id === actif;
          return (
            <Pressable
              key={o.id}
              role={web ? 'link' : 'tab'}
              aria-selected={web ? undefined : courant}
              aria-current={web && courant ? 'page' : undefined}
              {...(web ? { href: o.chemin } : {})}
              onPress={(e) => {
                // Un clic simple reste dans l'application ; avec une touche, le navigateur ouvre le lien.
                if (web && (e.ctrlKey || e.metaKey || e.shiftKey)) return;
                e?.preventDefault?.();
                aller(o.id);
              }}
              style={({ pressed, hovered }) => [s.onglet, courant && s.actif, (hovered || pressed) && !courant && s.survol]}
            >
              <Text style={[T.texte, { color: courant ? C.fane : C.doux, fontWeight: courant ? '700' : '400', textAlign: 'center' }]}>{o.titre}</Text>
            </Pressable>
          );
        })}
      </View>
    </View>
  );
}

const s = StyleSheet.create({
  barre: { borderTopWidth: 1, borderTopColor: C.filet, backgroundColor: C.fond },
  rang: { flexDirection: 'row', gap: 8, padding: 8, width: '100%', maxWidth: 560, alignSelf: 'center' },
  // Un fond dès le départ : sans lui, Android peut perdre les coins arrondis de l'onglet actif.
  onglet: { flex: 1, minHeight: 48, borderRadius: 999, alignItems: 'center', justifyContent: 'center', backgroundColor: C.fond },
  actif: { backgroundColor: C.pale },
  survol: { backgroundColor: C.pale },
});
