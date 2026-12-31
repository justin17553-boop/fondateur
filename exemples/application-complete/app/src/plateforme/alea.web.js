// getRandomValues existe aussi en http hors « localhost », au contraire de randomUUID.
export const alea = () => [...window.crypto.getRandomValues(new Uint8Array(16))].map((o) => o.toString(16).padStart(2, '0')).join('');
