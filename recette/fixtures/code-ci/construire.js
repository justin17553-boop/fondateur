import { mkdir, writeFile } from 'node:fs/promises'
import { rappel } from './rappel.js'

await mkdir('dist', { recursive: true })
await writeFile('dist/rappels.json', JSON.stringify(['2027-01-12', '2027-03-01'].map((jour) => ({ jour, rappel: rappel(jour) }))))
