import { riverEndOf } from './front-page';

// L2-001 AC2 with AGENTS.md "bound what grows" (ADR 0107): the river ends with More stories while
// older stories follow, with the capped line once 60 show, and with nothing at the end.
describe('riverEndOf', () => {
  it.each([
    [12, true, 'more'],
    [48, true, 'more'],
    [59, true, 'more'],
    [60, true, 'capped'],
    [60, false, 'end'],
    [5, false, 'end'],
    [0, false, 'end'],
  ] as const)('with %i shown and more %s ends with %s', (shown, more, end) => {
    expect(riverEndOf(shown, more)).toBe(end);
  });
});
