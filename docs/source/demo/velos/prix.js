// 15 € par jour ; à partir de trois jours, 12 € par jour.
export function prix(jours) {
  if (jours > 3) return jours * 12
  return jours * 15
}
