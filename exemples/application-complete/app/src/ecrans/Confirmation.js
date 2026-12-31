import { useRef, useState } from 'react';
import { StyleSheet, Text, View } from 'react-native';
import { T } from '../ui/theme';
import { Bouton, Message, Titre } from '../ui/composants';
import { dateLongue, euros, lieuEtHoraires, limite, paniers, INSEC } from '../logique/format.mjs';
import { rappelPossible } from '../logique/rappel.mjs';
import { NUMERO_MARAICHERE } from '../logique/textes.mjs';
import { programmerRappel, rappelDisponible } from '../plateforme/rappel';

export function Confirmation({ app, resultat, voir }) {
  const { entree, gardee } = resultat;
  const { commande, lieu } = entree;
  const [rappel, setRappel] = useState(null);
  const demande = useRef(false);
  const lim = limite(commande.limiteAnnulation);

  async function rappeler() {
    if (demande.current) return;
    demande.current = true;
    try {
      const id = await programmerRappel(entree);
      if (id) {
        await app.magasin.garder({ ...entree, rappel: id });
        setRappel(`Rappel prévu ${dateLongue(commande.vendredi)} à 14${INSEC}h.`);
      } else {
        setRappel('Les notifications sont désactivées. Votre commande reste enregistrée.');
        demande.current = false;
      }
    } catch {
      setRappel('Le rappel n’a pas pu être programmé. Votre commande reste enregistrée.');
      demande.current = false;
    }
  }

  return (
    <View style={s.bloc}>
      <Titre focaliser>C’est noté.</Titre>
      <Text style={T.texte}>{`${paniers(commande.petit, commande.grand)}, ${dateLongue(commande.vendredi)}, ${lieuEtHoraires(lieu)}.`}</Text>
      <Text style={[T.fort, T.chiffres]}>{`${euros(commande.totalCentimes)} à payer sur place.`}</Text>
      {gardee ? (
        <>
          <Text style={T.texte}>{`Annulation possible jusqu’au ${lim.court} à ${lim.heure}, depuis cet appareil.`}</Text>
          <Bouton titre="Voir ma commande" onPress={voir} />
          {rappelDisponible && rappelPossible(commande.vendredi, Date.now()) ? (
            <Bouton titre="Me le rappeler vendredi" secondaire onPress={rappeler} />
          ) : null}
        </>
      ) : (
        <Message role="alert" style={T.texte}>{`Cet appareil n’a pas pu garder la commande. Pour annuler, appelez ${NUMERO_MARAICHERE}.`}</Message>
      )}
      <Message role="status" style={T.texte}>{rappel}</Message>
    </View>
  );
}

const s = StyleSheet.create({ bloc: { gap: 16 } });
