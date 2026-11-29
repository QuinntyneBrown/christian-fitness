import { answerStoryImages } from '../fixtures/admin-stories';
import {
  answerFrontPage,
  answerMostRead,
  answerRailEvents,
  FRONT_PAGE,
  MOST_READ,
  NEXT_FOUR,
  riverPage,
} from '../fixtures/front-page';
import { STORY_NOW } from '../fixtures/stories';
import { expect, test, type ApiHandlers, type ApiReply } from '../fixtures/test';
import { WebLandingPage } from '../page-objects/web/landing.page';
import { WebTopicMenu } from '../page-objects/web/topic-menu';

const SIGNED_OUT: ApiReply = {
  status: 401,
  headers: { 'content-type': 'application/problem+json' },
  json: { status: 401, code: 'unauthenticated' },
};

/** A visitor with a front page long enough to scroll. */
async function asVisitor(page: import('@playwright/test').Page, api: ApiHandlers): Promise<void> {
  await page.clock.setFixedTime(STORY_NOW);
  api.on('GET', '/api/session', () => SIGNED_OUT);
  answerStoryImages(api);
  answerFrontPage(api, { ...FRONT_PAGE, latest: riverPage(0, 12) });
  answerRailEvents(api, NEXT_FOUR);
  answerMostRead(api, MOST_READ);
}

const MAIN_TOPICS = [
  ['Training', 'training'],
  ['Nutrition', 'nutrition'],
  ['Faith & Body', 'faith-body'],
  ['Life Stages', 'life-stages'],
  ['Community', 'community'],
  ['Pros', 'pros'],
  ['Tech & Gear', 'tech-gear'],
];

// L2-088: the topic menu as a column at the left of a window at least 1280 px wide.
test.describe('Member app, topic menu rail', () => {
  test.use({ viewport: { width: 1280, height: 800 } });

  test(
    'at 1280 px the front page shows the topic menu at the left, with no Menu button',
    { tag: '@critical' },
    async ({ page, api }) => {
      await asVisitor(page, api);
      const landing = new WebLandingPage(page);
      const menu = new WebTopicMenu(page);

      await landing.open();

      await expect(menu.nav).toBeVisible();
      await expect(landing.openMenu).toBeHidden();
      await expect(menu.current).toHaveText('Latest stories');
      await expect(menu.link('Latest stories')).toHaveAttribute('href', '/');
      await expect(menu.heading).toHaveText('Topics');
      await expect(menu.mainTopics).toHaveText(MAIN_TOPICS.map(([name]) => name));
      for (const [name, slug] of MAIN_TOPICS) {
        await expect(menu.link(name)).toHaveAttribute('href', `/topics/${slug}`);
      }
      await expect(menu.moreLinks).toHaveText(['The Abundant Weekly', 'Subscribe & RSS']);
      await expect(menu.link('The Abundant Weekly')).toHaveAttribute('href', '/newsletter');
      await expect(menu.link('Subscribe & RSS')).toHaveAttribute('href', '/subscribe#rss');
      const menuBox = (await menu.nav.boundingBox())!;
      const leadBox = (await landing.lead.boundingBox())!;
      expect(menuBox.x + menuBox.width).toBeLessThanOrEqual(leadBox.x);
      // It stays in view under the masthead while the page scrolls (L2-002 AC4).
      expect(await menu.topAfterScrolling()).toBe(await landing.mastheadHeight());
    },
  );

  test('every main topic starts closed, and its button shows its sub-topics without leaving', async ({
    page,
    api,
  }) => {
    await asVisitor(page, api);
    const landing = new WebLandingPage(page);
    const menu = new WebTopicMenu(page);
    await landing.open();

    await expect
      .poll(() => menu.toggleNames())
      .toEqual(
        MAIN_TOPICS.filter(([name]) => name !== 'Pros').map(([name]) => `${name} sub-topics`),
      );
    await expect(menu.subtopics).toHaveCount(0);
    await expect(menu.toggle('Nutrition')).toHaveAttribute('aria-expanded', 'false');

    await menu.toggle('Nutrition').click();

    await expect(menu.toggle('Nutrition')).toHaveAttribute('aria-expanded', 'true');
    await expect(menu.subtopics).toHaveText(['Meal Prep', 'Fasting']);
    await expect(menu.link('Fasting')).toHaveAttribute('href', '/topics/fasting');
    await expect(menu.toggle('Nutrition')).toBeFocused();
    await expect(page).toHaveURL(/\/$/);

    await menu.toggle('Nutrition').press('Enter');

    await expect(menu.toggle('Nutrition')).toHaveAttribute('aria-expanded', 'false');
    await expect(menu.subtopics).toHaveCount(0);
    await expect(menu.toggle('Nutrition')).toBeFocused();
  });

  test('a link in the menu opens its page inside the app', async ({ page, api }) => {
    await asVisitor(page, api);
    api.on('GET', '/api/public/newsletter/issues/latest', () => ({ status: 404, json: {} }));
    const landing = new WebLandingPage(page);
    const menu = new WebTopicMenu(page);
    await landing.open();

    await menu.link('The Abundant Weekly').click();

    await expect(page).toHaveURL(/\/newsletter$/);
  });
});
