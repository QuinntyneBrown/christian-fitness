import { websiteLinkOf } from '../directory/listing-profile-view';

/** Whose page the facts came from: a Services professional's or a directory listing's. */
export type SourcedKind = 'professional' | 'listing';

/** What the source note says of a professional or listing made from public pages (journey 37). */
export interface SourcedNoteView {
  text: string;
  /** The source's address, or none when it may not be linked (only https is). */
  sourceHref: string | null;
  sourceHost: string;
  /** Send feedback, chosen as a correction. */
  correctionHref: string;
  /** What the correction should name: feedback knows the page, not which listing it showed. */
  hint: string;
}

// The feedback address names the route template, not the listing (ADR 0109).
const WORDS: Record<SourcedKind, Pick<SourcedNoteView, 'text' | 'correctionHref' | 'hint'>> = {
  professional: {
    text: "Listed by CF Team from their public page. They didn't apply and have no account here, and Christian Fitness doesn't endorse them.",
    correctionHref: '/feedback?about=page%3Aservices%2F%3Aid&kind=correction',
    hint: 'Name the professional in your note.',
  },
  listing: {
    text: "Listed by CF Team from public pages. Verified means we confirmed it exists from those sources; it isn't an endorsement.",
    correctionHref: '/feedback?about=page%3Adirectory%2F%3Aid&kind=correction',
    hint: 'Name the listing in your note.',
  },
};

/** The note for `sourceUrl`, or none when nothing was made from a public page. */
export function sourcedNoteOf(
  sourceUrl: string | null | undefined,
  of: SourcedKind,
): SourcedNoteView | null {
  if (sourceUrl === null || sourceUrl === undefined) return null;
  const link = websiteLinkOf(sourceUrl);
  return { ...WORDS[of], sourceHref: link?.href ?? null, sourceHost: link?.text ?? '' };
}
