// IDENTIFIANT PROVISOIRE, à remplacer avant tout envoi aux magasins (il ne se change plus après la
// première publication). Google Play refuse « com.example » : c'est voulu.
const IDENTIFIANT_PROVISOIRE = 'com.example.paniersdelysande';
const FOND = '#F5F7EF';

// Autorisations que des bibliothèques ajoutent sans que l'application s'en serve. Restent attendues :
// INTERNET, POST_NOTIFICATIONS, RECEIVE_BOOT_COMPLETED (rappel gardé après redémarrage), et celles
// que la bibliothèque de notifications tire sans danger (WAKE_LOCK, ACCESS_NETWORK_STATE).
const AUTORISATIONS_BLOQUEES = [
  'android.permission.READ_EXTERNAL_STORAGE',
  'android.permission.WRITE_EXTERNAL_STORAGE',
  'android.permission.SYSTEM_ALERT_WINDOW',
  'android.permission.VIBRATE',
  // Ajoutées par androidx.biometric (via expo-secure-store) : sans requireAuthentication, inutiles.
  'android.permission.USE_BIOMETRIC',
  'android.permission.USE_FINGERPRINT',
  'android.permission.READ_APP_BADGE',
  'com.google.android.c2dm.permission.RECEIVE',
  'com.google.android.finsky.permission.BIND_GET_INSTALL_REFERRER_SERVICE',
  'com.anddoes.launcher.permission.UPDATE_COUNT',
  'com.htc.launcher.permission.READ_SETTINGS',
  'com.htc.launcher.permission.UPDATE_SHORTCUT',
  'com.huawei.android.launcher.permission.CHANGE_BADGE',
  'com.huawei.android.launcher.permission.READ_SETTINGS',
  'com.huawei.android.launcher.permission.WRITE_SETTINGS',
  'com.majeur.launcher.permission.UPDATE_BADGE',
  'com.oppo.launcher.permission.READ_SETTINGS',
  'com.oppo.launcher.permission.WRITE_SETTINGS',
  'com.sec.android.provider.badge.permission.READ',
  'com.sec.android.provider.badge.permission.WRITE',
  'com.sonyericsson.home.permission.BROADCAST_BADGE',
  'com.sonymobile.home.permission.PROVIDER_INSERT_BADGE',
  'me.everything.badger.permission.BADGE_COUNT_READ',
  'me.everything.badger.permission.BADGE_COUNT_WRITE',
];

// Le rappel est local : pas de droit « notifications envoyées par un serveur » sur iOS.
const sansPushIOS = (config) => require('expo/config-plugins').withEntitlementsPlist(config, (c) => {
  delete c.modResults['aps-environment'];
  return c;
});

module.exports = {
  expo: {
    name: 'Paniers Lysande',
    slug: 'paniers-de-lysande',
    version: '1.0.0',
    orientation: 'default',
    userInterfaceStyle: 'light',
    icon: './assets/icone.png',
    platforms: ['web', 'android', 'ios'],
    ios: {
      bundleIdentifier: IDENTIFIANT_PROVISOIRE,
      buildNumber: '1',
      supportsTablet: false,
      // Aucune connexion en clair : l'API distribuée est en https.
      infoPlist: { NSAppTransportSecurity: { NSAllowsArbitraryLoads: false } },
    },
    android: {
      package: IDENTIFIANT_PROVISOIRE,
      versionCode: 1,
      allowBackup: false,
      adaptiveIcon: { foregroundImage: './assets/icone-adaptative.png', backgroundColor: FOND },
      blockedPermissions: AUTORISATIONS_BLOQUEES,
    },
    web: { bundler: 'metro', output: 'single' },
    experiments: { baseUrl: '/app' },
    plugins: [
      sansPushIOS,
      ['expo-notifications', { icon: './assets/icone-notification.png', color: '#24532F' }],
      ['expo-secure-store', { faceIDPermission: false }],
      ['expo-splash-screen', { image: './assets/demarrage.png', imageWidth: 200, backgroundColor: FOND }],
      'expo-status-bar',
    ],
  },
};
