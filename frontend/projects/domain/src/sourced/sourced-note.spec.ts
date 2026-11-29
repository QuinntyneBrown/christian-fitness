import { sourcedNoteOf } from './sourced-note';

// Journey 37: what a professional or a listing made from public pages says about itself.
describe('sourcedNoteOf', () => {
  it.each([{ sourceUrl: null }, { sourceUrl: undefined }])(
    'says nothing when the source is $sourceUrl',
    ({ sourceUrl }) => {
      expect(sourcedNoteOf(sourceUrl, 'professional')).toBeNull();
    },
  );

  it.each([
    {
      of: 'professional' as const,
      text: "Listed by CF Team from their public page. They didn't apply and have no account here, and Christian Fitness doesn't endorse them.",
      hint: 'Name the professional in your note.',
      correctionHref: '/feedback?about=page%3Aservices%2F%3Aid&kind=correction',
    },
    {
      of: 'listing' as const,
      text: "Listed by CF Team from public pages. Verified means we confirmed it exists from those sources; it isn't an endorsement.",
      hint: 'Name the listing in your note.',
      correctionHref: '/feedback?about=page%3Adirectory%2F%3Aid&kind=correction',
    },
  ])('words a sourced $of', ({ of, ...words }) => {
    expect(sourcedNoteOf('https://www.example.org/team', of)).toEqual({
      ...words,
      sourceHref: 'https://www.example.org/team',
      sourceHost: 'example.org',
    });
  });

  it.each([
    'http://example.org/',
    'javascript:alert(1)',
    'https://user:secret@example.org/',
    'not an address',
    '',
  ])('still says it is sourced, but links nothing, for "%s"', (sourceUrl) => {
    expect(sourcedNoteOf(sourceUrl, 'professional')).toMatchObject({
      sourceHref: null,
      sourceHost: '',
      hint: 'Name the professional in your note.',
    });
  });
});
