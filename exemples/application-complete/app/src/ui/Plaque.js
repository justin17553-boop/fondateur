// La plaque de 40 : une case par panier de la semaine. Les cases sont décoratives, le texte dit tout.
import { useEffect, useRef } from 'react';
import { Animated, StyleSheet, Text, View } from 'react-native';
import { C, T } from './theme';
import { useMouvementReduit } from './mouvement';
import { web } from './composants';

function Choisie({ reduit }) {
  const opacite = useRef(new Animated.Value(reduit ? 1 : 0)).current;
  useEffect(() => {
    Animated.timing(opacite, { toValue: 1, duration: reduit ? 0 : 160, useNativeDriver: !web }).start();
  }, [reduit]);
  return (
    <Animated.View testID="case-choisie" style={[s.case, s.choisie, { opacity: opacite }]}>
      <View style={s.point} />
    </Animated.View>
  );
}

export function Plaque({ capacite = 40, restants, choisies = 0 }) {
  const reduit = useMouvementReduit();
  const connu = restants != null;
  const prises = connu ? capacite - restants : 0;
  const choix = connu ? Math.min(choisies, restants) : 0;
  const cases = Array.from({ length: capacite }, (_, i) => (i < prises ? 'prise' : i < prises + choix ? 'choisie' : 'libre'));
  const rangs = Array.from({ length: Math.ceil(capacite / 8) }, (_, r) => cases.slice(r * 8, r * 8 + 8));
  return (
    <View style={s.bloc}>
      <View aria-hidden style={s.plaque} accessibilityElementsHidden importantForAccessibility="no-hide-descendants">
        {rangs.map((rang, r) => (
          <View key={r} style={s.rang}>
            {rang.map((etat, i) => (
              <View key={i} style={s.alveole}>
                {etat === 'choisie'
                  ? <Choisie reduit={reduit} />
                  : <View testID={`case-${etat}`} style={[s.case, etat === 'prise' ? s.prise : s.libre]} />}
              </View>
            ))}
          </View>
        ))}
      </View>
      {!connu ? <Text style={T.texte}>{`${capacite} paniers par semaine au plus.`}</Text> : (
        <>
          <Text style={[T.texte, T.chiffres]}>
            {restants === 0 ? <Text style={T.fort}>Complet</Text> : (
              <><Text style={T.fort}>{`${restants} panier${restants > 1 ? 's' : ''} libre${restants > 1 ? 's' : ''}`}</Text>{` sur ${capacite}`}</>
            )}
          </Text>
          <View style={s.legende} aria-hidden accessibilityElementsHidden importantForAccessibility="no-hide-descendants">
            {[['Réservés', s.prise], ['Libres', s.libre], ['Votre choix', s.choisie]].map(([nom, style]) => (
              <View key={nom} style={s.entree}>
                <View style={[s.pastille, style]} />
                <Text style={T.petit}>{nom}</Text>
              </View>
            ))}
          </View>
        </>
      )}
    </View>
  );
}

const s = StyleSheet.create({
  bloc: { width: '100%', maxWidth: 480, gap: 8 },
  plaque: { backgroundColor: C.surface, borderRadius: 18, padding: 12, gap: 6, borderWidth: 1, borderColor: C.filet },
  rang: { flexDirection: 'row', gap: 6 },
  alveole: { flex: 1, aspectRatio: 1 },
  case: { flex: 1, borderRadius: 6, alignItems: 'center', justifyContent: 'center' },
  libre: { borderWidth: 2, borderColor: C.contour, backgroundColor: C.surface },
  prise: { backgroundColor: C.fane },
  choisie: { backgroundColor: C.radis },
  point: { width: 8, height: 8, borderRadius: 4, backgroundColor: C.surface },
  legende: { flexDirection: 'row', flexWrap: 'wrap', columnGap: 16, rowGap: 4 },
  entree: { flexDirection: 'row', alignItems: 'center', gap: 4 },
  pastille: { width: 16, height: 16, borderRadius: 4 },
});
