// Lichess says what kind of puzzle each one is. This says it in plain words.

/** The first one that fits gets used, so the most useful ones come first. */
const THEMES: Record<string, string> = {
  backRankMate: 'A back rank checkmate: the king was stuck behind his own pieces.',
  smotheredMate: 'A smothered checkmate: the king was boxed in by his own pieces.',
  mateIn1: 'Checkmate in 1.',
  mateIn2: 'Checkmate in 2.',
  mateIn3: 'Checkmate in 3.',
  mate: 'A long checkmate.',
  fork: 'A fork: one piece attacks two things at once.',
  skewer: 'A skewer: the big piece has to move, and you take the one behind it.',
  pin: 'A pin: their piece can’t move without losing something bigger behind it.',
  doubleCheck: 'A double check: two pieces give check at once, so the king has to move.',
  discoveredAttack: 'A discovered attack: one piece moves away, and the one behind it attacks.',
  trappedPiece: 'A trapped piece: it had nowhere safe to go.',
  capturingDefender: 'Taking the defender: then nothing protects the piece you want.',
  deflection: 'A deflection: you pull a piece away from what it protects.',
  attraction: 'An attraction: you pull a piece onto a bad square.',
  hangingPiece: 'A free piece: nothing was protecting it.',
  promotion: 'A promotion: your pawn makes it to the end.',
  sacrifice: 'A sacrifice: you give something up to win more.',
  defensiveMove: 'A good defense: you had to stop their plan first.',
}

export function themeInWords(themes: string[]): string {
  const name = Object.keys(THEMES).find((name) => themes.includes(name))
  return name ? THEMES[name] : ''
}
