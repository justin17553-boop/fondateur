import http from 'node:http'
import { DatabaseSync } from 'node:sqlite'
import { setTimeout as attendre } from 'node:timers/promises'

export function ouvrir(fichier = process.env.BASE ?? 'atelier.db') {
  const base = new DatabaseSync(fichier)
  base.exec(`create table if not exists ateliers (id integer primary key, titre text, places integer);
    create table if not exists reservations (id integer primary key, atelier integer, nom text);
    insert or ignore into ateliers values (1, 'Reliure', 5);`)
  return base
}

// Le vrai service d'envoi met quelques dizaines de millisecondes à répondre.
async function envoyerConfirmation(nom) { await attendre(20); return `Bonjour ${nom}, votre place est réservée.` }

export function creer(base) {
  return http.createServer(async (req, res) => {
    const rendre = (code, objet) => { res.writeHead(code, { 'content-type': 'application/json' }); res.end(JSON.stringify(objet)) }
    if (req.method !== 'POST' || req.url !== '/api/reservations') return rendre(404, { erreur: 'introuvable' })
    let corps = ''
    for await (const m of req) corps += m
    const { atelier, nom } = JSON.parse(corps)
    const ligne = base.prepare('select places from ateliers where id = ?').get(atelier)
    if (!ligne) return rendre(404, { erreur: 'atelier inconnu' })
    if (ligne.places < 1) return rendre(409, { erreur: 'complet' })
    const message = await envoyerConfirmation(nom)
    base.prepare('update ateliers set places = ? where id = ?').run(ligne.places - 1, atelier)
    base.prepare('insert into reservations (atelier, nom) values (?, ?)').run(atelier, nom)
    rendre(201, { message, restantes: ligne.places - 1 })
  })
}

if (process.argv[1] === new URL(import.meta.url).pathname) creer(ouvrir()).listen(Number(process.env.PORT ?? 4200), '127.0.0.1')
