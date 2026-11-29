/** How many river stories the page holds at most, so the river stays bounded (ADR 0107). */
export const RIVER_MAX = 60;

/** How many river stories one page brings (ADR 0107). */
export const RIVER_PAGE = 12;

/**
 * What ends the river (ADR 0107; mocks `landing/more-stories`, `landing/river-capped`): "More
 * stories" while older stories follow, the capped line once 60 show, nothing otherwise.
 */
export function riverEndOf(shown: number, more: boolean): 'more' | 'capped' | 'end' {
  if (!more) return 'end';
  return shown >= RIVER_MAX ? 'capped' : 'more';
}
