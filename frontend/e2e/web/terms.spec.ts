import { expect, test, SIGNED_IN } from '../fixtures/test';
import { LegalPage } from '../page-objects/web/legal.page';

for (const signedIn of [false, true]) {
  test(
    'Read Terms of Service ' + (signedIn ? 'as a member' : 'as a visitor'),
    async ({ page, api }) => {
      const calls: string[] = [];
      page.on('request', (request) => {
        if (new URL(request.url()).pathname.startsWith('/api/')) calls.push(request.method());
      });
      if (signedIn) api.on('GET', '/api/session', () => ({ json: SIGNED_IN }));
      const legal = new LegalPage(page);
      await legal.open('/terms');
      await expect(legal.heading).toHaveText('Terms of Service');
      await expect(page).toHaveTitle('Terms of Service · Christian Fitness');
      await expect(legal.effective).toHaveText('Effective April 1, 2026');
      await expect(legal.eventTerms).toContainText(
        'cancel your registration before the event starts',
      );
      await expect(legal.summary).toBeVisible();
      await expect(legal.note).toContainText('The full text below is what applies');
      await expect(legal.sections).toHaveCount(9);
      await expect(legal.contact).toContainText('privacy@christian.fitness');
      await expect(legal.contact).toContainText(
        '2091 Hurontario Street, Mississauga, Ontario, L5A 4E6',
      );
      await expect(legal.feedbackLink).toHaveAttribute('href', '/feedback');
      await expect(legal.headerLink('Privacy Policy')).toHaveAttribute('href', '/privacy');
      await expect(legal.headerLink('Christian Fitness')).toHaveAttribute('href', '/');
      expect(calls).toEqual([]);
    },
  );
}

// L2-067 AC8 with L2-083: the Terms claim no checking that did not happen.
test('The Terms say listings made from public pages were not checked, and date the correction', async ({
  page,
}) => {
  const legal = new LegalPage(page);
  await legal.open('/terms');
  await expect(legal.shortVersion).toContainText(
    'others we listed from their public pages without checking their credentials',
  );
  await expect(legal.shortVersion).not.toContainText('We check them');
  await expect(legal.directoryTerms).toContainText(
    'They did not apply, we have not checked their credentials, and a listing is not an endorsement.',
  );
  await expect(legal.directoryTerms).toContainText('Corrected November 29, 2026');
  await expect(legal.effective).toHaveText('Effective April 1, 2026');
});
