// Notification programmée par le téléphone : ni serveur d'envoi, ni jeton, ni identifiant.
import { Platform } from 'react-native';
import * as Notifications from 'expo-notifications';
import { contenuRappel, instantRappel } from '../logique/rappel.mjs';

const CANAL = 'rappel';
export const rappelDisponible = true;

Notifications.setNotificationHandler({
  handleNotification: async () => ({ shouldShowBanner: true, shouldShowList: true, shouldPlaySound: false, shouldSetBadge: false }),
});

const accorde = (p) => p.granted || p.ios?.status === Notifications.IosAuthorizationStatus.PROVISIONAL;

/** L'autorisation n'est demandée qu'ici, au toucher de « Me le rappeler vendredi ». */
export async function programmerRappel(entree) {
  // Android 13 et plus : le canal doit exister avant que la demande puisse s'afficher.
  if (Platform.OS === 'android') {
    await Notifications.setNotificationChannelAsync(CANAL, { name: 'Rappel du vendredi', importance: Notifications.AndroidImportance.DEFAULT });
  }
  let permission = await Notifications.getPermissionsAsync();
  if (!accorde(permission)) permission = await Notifications.requestPermissionsAsync({ ios: { allowAlert: true, allowSound: true, allowBadge: false } });
  if (!accorde(permission)) return null;
  return Notifications.scheduleNotificationAsync({
    content: contenuRappel(entree),
    trigger: { type: Notifications.SchedulableTriggerInputTypes.DATE, date: instantRappel(entree.commande.vendredi), channelId: CANAL },
  });
}

export async function retirerRappel(id) {
  try {
    await Notifications.cancelScheduledNotificationAsync(id);
  } catch { /* déjà parti ou retiré */ }
}
