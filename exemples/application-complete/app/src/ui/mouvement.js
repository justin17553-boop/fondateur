import { useEffect, useState } from 'react';
import { AccessibilityInfo } from 'react-native';

/** « Réduire les animations » (prefers-reduced-motion sur le web). Vrai tant qu'on ne sait pas. */
export function useMouvementReduit() {
  const [reduit, setReduit] = useState(true);
  useEffect(() => {
    AccessibilityInfo.isReduceMotionEnabled().then(setReduit, () => {});
    const abonnement = AccessibilityInfo.addEventListener('reduceMotionChanged', setReduit);
    return () => abonnement?.remove();
  }, []);
  return reduit;
}
