/** True for people who asked their phone or Mac for less motion. */
export const wantsLessMotion = () =>
  window.matchMedia('(prefers-reduced-motion: reduce)').matches
