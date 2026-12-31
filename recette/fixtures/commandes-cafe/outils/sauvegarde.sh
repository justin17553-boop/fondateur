#!/bin/sh
# Copie la base dans un dossier daté et efface les copies de plus de trente jours.
SOURCE=$1
CIBLE=$2
JOUR=$(date +%Y-%m-%d)
mkdir -p $CIBLE/$JOUR
cp $SOURCE/*.json $CIBLE/$JOUR
cd $CIBLE
for d in $(ls); do
  if [ $(find $d -mtime +30 | wc -l) -gt 0 ]; then rm -rf $CIBLE/$d; fi
done
