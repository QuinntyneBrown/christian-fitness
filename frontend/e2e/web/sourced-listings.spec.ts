import type { Page } from '@playwright/test';
import { answerFeedbackForm } from '../fixtures/feedback';
import { answerListingProfile, LAKESHORE } from '../fixtures/listing-profile';
import {
  answerContactLink,
  answerService,
  answerServices,
  MARCUS,
  SOURCED_PHYSIO,
} from '../fixtures/services';
import { expect, test } from '../fixtures/test';
import { WebFeedbackPage } from '../page-objects/web/feedback.page';
import { WebListingProfilePage } from '../page-objects/web/listing-profile.page';
import { WebServiceDetailPage } from '../page-objects/web/service-detail.page';
import { WebServicesPage } from '../page-objects/web/services.page';

const SOURCED_STATEMENT =
  "Listed by CF Team from their public page. They didn't apply and have no account here, " +
  "and Christian Fitness doesn't endorse them.";
const LISTING_STATEMENT =
  'Listed by CF Team from public pages. Verified means we confirmed it exists from those ' +
  "sources; it isn't an endorsement.";

/** Records `window.open` calls instead of opening a window, so no request leaves the machine. */
async function recordWindows(page: Page): Promise<() => Promise<string[][]>> {
  await page.addInitScript(() => {
    const opened: string[][] = [];
    (window as unknown as { __opened: string[][] }).__opened = opened;
    window.open = (url, target, features) => {
      opened.push([String(url), target ?? '', features ?? '']);
      return null;
    };
  });
  return () => page.evaluate(() => (window as unknown as { __opened: string[][] }).__opened);
}

// Journey 37, sourced content: a professional CF Team listed from their public page, and a directory
// listing made from public pages, each say so, link their source and take corrections.
test.describe('Member app, listings made from public pages', () => {
  test('a sourced professional shows the source, and Contact on their website as the only action', async ({
    page,
    api,
  }) => {
    const opened = await recordWindows(page);
    answerServices(api, [SOURCED_PHYSIO, MARCUS]);
    const asked = answerContactLink(api, 'https://leslievillephysio.example/contact');
    const services = new WebServicesPage(page);

    await services.open();

    await expect(services.sourceStatement).toHaveText(SOURCED_STATEMENT);
    await expect(services.sourceLink).toHaveAccessibleName(
      'Source: leslievillephysio.example (opens in a new tab)',
    );
    await expect(services.sourceLink).toHaveAttribute(
      'href',
      'https://www.leslievillephysio.example/team',
    );
    await expect(services.sourceLink).toHaveAttribute('target', '_blank');
    await expect(services.sourceLink).toHaveAttribute('rel', 'noopener noreferrer');
    await expect(services.sourceHint).toHaveText('Name the professional in your note.');
    await expect(services.contactDestination).toHaveText('Opens their own website in a new tab.');
    await expect(services.detail.getByRole('button')).toHaveText(['Contact on their website']);
    await expect(services.detail).not.toContainText(/Verified|unverified/i);

    await services.contactButton.click();

    await expect
      .poll(opened)
      .toEqual([['https://leslievillephysio.example/contact', '_blank', 'noopener,noreferrer']]);
    expect(asked).toHaveLength(1);
  });

  test('Ask for a correction or removal opens Send feedback as a correction', async ({
    page,
    api,
  }) => {
    answerService(api, [SOURCED_PHYSIO]);
    const asked = answerFeedbackForm(api);
    const detail = new WebServiceDetailPage(page);
    await detail.open(SOURCED_PHYSIO.id);

    await detail.correctionLink.click();

    const feedback = new WebFeedbackPage(page);
    await expect(feedback.chipValue).toHaveText('Professional');
    expect(await feedback.kindChoices()).toMatchObject({ chosen: 'Correction' });
    expect(asked).toEqual(['page:services/:id']);
  });

  test('a source address that is not https is never linked, and a correction can still be asked for', async ({
    page,
    api,
  }) => {
    answerService(api, [{ ...SOURCED_PHYSIO, sourceUrl: 'http://leslievillephysio.example/' }]);
    const detail = new WebServiceDetailPage(page);

    await detail.open(SOURCED_PHYSIO.id);

    await expect(detail.sourceStatement).toHaveText(SOURCED_STATEMENT);
    await expect(detail.correctionLink).toBeVisible();
    await expect(detail.sourceLink).toHaveCount(0);
    await expect(detail.requestButton).toHaveCount(0);
    await expect(detail.messageButton).toHaveCount(0);
  });

  test('a professional who applied keeps the verified line and has no source note', async ({
    page,
    api,
  }) => {
    answerService(api, [MARCUS]);
    const detail = new WebServiceDetailPage(page);

    await detail.open(MARCUS.id);

    await expect(detail.requestButton).toBeVisible();
    expect((await detail.view()).verified).toBe('Verified by Christian Fitness, March 2026');
    await expect(detail.sourceStatement).toHaveCount(0);
    await expect(detail.correctionLink).toHaveCount(0);
    await expect(detail.sourceLink).toHaveCount(0);
  });

  test('a sourced directory listing keeps Verified, says what it means and links its source', async ({
    page,
    api,
  }) => {
    answerListingProfile(api, [
      { ...LAKESHORE, sourceUrl: 'https://lakeshore-runners.example/about' },
    ]);
    const asked = answerFeedbackForm(api);
    const profile = new WebListingProfilePage(page);

    await profile.open(LAKESHORE.id);

    await expect(profile.sourceStatement).toHaveText(LISTING_STATEMENT);
    await expect(profile.sourceLink).toHaveAccessibleName(
      'Source: lakeshore-runners.example (opens in a new tab)',
    );
    await expect(profile.sourceLink).toHaveAttribute(
      'href',
      'https://lakeshore-runners.example/about',
    );
    await expect(profile.sourceLink).toHaveAttribute('rel', 'noopener noreferrer');
    await expect(profile.sourceHint).toHaveText('Name the listing in your note.');
    expect((await profile.headView()).verified).toBe('Verified');
    await expect(profile.main).not.toContainText(/unverified/i);

    await profile.correctionLink.click();

    const feedback = new WebFeedbackPage(page);
    await expect(feedback.chipValue).toHaveText('Listing');
    expect(await feedback.kindChoices()).toMatchObject({ chosen: 'Correction' });
    expect(asked).toEqual(['page:directory/:id']);
  });

  test('a listing that was not made from public pages has no source note', async ({
    page,
    api,
  }) => {
    answerListingProfile(api, [LAKESHORE]);
    const profile = new WebListingProfilePage(page);

    await profile.open(LAKESHORE.id);

    await expect(profile.facts).toBeVisible();
    await expect(profile.sourceStatement).toHaveCount(0);
    await expect(profile.correctionLink).toHaveCount(0);
    await expect(profile.sourceLink).toHaveCount(0);
  });
});
