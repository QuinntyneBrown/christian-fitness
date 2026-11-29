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
import { answerStories, CHURCH_GYM, STORY_NOW } from '../fixtures/stories';
import { expect, test, type ApiHandlers, type ApiReply } from '../fixtures/test';
import { WebHomePage } from '../page-objects/web/home.page';
import { WebLandingPage } from '../page-objects/web/landing.page';
import { WebStoryPage } from '../page-objects/web/story.page';
import { WebTopicMenu } from '../page-objects/web/topic-menu';
import { WebTopicMenuDialog } from '../page-objects/web/topic-menu-dialog';
import { WebTopicPage } from '../page-objects/web/topic.page';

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

// L2-088 AC2, AC3: below 1280 px the menu flies out from the left over a scrim.
test.describe('Member app, topic menu flyout', () => {
  test.use({ viewport: { width: 1279, height: 800 } });

  test(
    'below 1280 px "Open menu" opens the topics as a modal dialog from the left',
    { tag: '@critical' },
    async ({ page, api }) => {
      await asVisitor(page, api);
      const flyout = new WebTopicMenuDialog(page);
      await new WebLandingPage(page).open();
      await expect(flyout.openMenu).toHaveAttribute('aria-expanded', 'false');
      await expect(flyout.rail).toBeHidden();

      await flyout.open();

      await expect(flyout.openMenu).toHaveAttribute('aria-expanded', 'true');
      await expect(flyout.dialog).toHaveAttribute('aria-modal', 'true');
      await expect(flyout.closeMenu).toBeFocused();
      await expect(flyout.lockup).toBeVisible();
      await expect(flyout.menu.current).toHaveText('Latest stories');
      await expect.poll(() => flyout.panel()).toEqual({ x: 0, width: 300 });
      // Focus stays inside, both ways round.
      for (let i = 0; i < 14; i++) {
        await page.keyboard.press('Tab');
        expect(await flyout.focusInside()).toBe(true);
      }
      for (let i = 0; i < 14; i++) {
        await page.keyboard.press('Shift+Tab');
        expect(await flyout.focusInside()).toBe(true);
      }
    },
  );

  test('Close menu, Escape and the scrim each close it and return focus to Open menu', async ({
    page,
    api,
  }) => {
    await asVisitor(page, api);
    const flyout = new WebTopicMenuDialog(page);
    await new WebLandingPage(page).open();

    for (const close of [
      () => flyout.closeMenu.click(),
      () => page.keyboard.press('Escape'),
      () => flyout.clickScrim(),
    ]) {
      await flyout.open();
      await close();
      await expect(flyout.dialog).toHaveCount(0);
      await expect(flyout.openMenu).toBeFocused();
      await expect(flyout.openMenu).toHaveAttribute('aria-expanded', 'false');
    }
  });

  test('a chosen topic closes the menu and opens its page', async ({ page, api }) => {
    await asVisitor(page, api);
    const flyout = new WebTopicMenuDialog(page);
    await new WebLandingPage(page).open();
    await flyout.open();

    await flyout.menu.link('Nutrition').click();

    await expect(page).toHaveURL(/\/topics\/nutrition$/);
    await expect(flyout.dialog).toHaveCount(0);
  });

  test('the branches stay as the reader set them, in the flyout and in the rail', async ({
    page,
    api,
  }) => {
    await asVisitor(page, api);
    const flyout = new WebTopicMenuDialog(page);
    const rail = new WebTopicMenu(page);
    await new WebLandingPage(page).open();
    await flyout.open();
    await flyout.menu.toggle('Training').click();
    await expect(flyout.menu.subtopics).toHaveCount(4);
    await flyout.closeMenu.click();

    await flyout.open();
    await expect(flyout.menu.toggle('Training')).toHaveAttribute('aria-expanded', 'true');
    // A window that reaches 1280 px closes the flyout; the rail takes over.
    await page.setViewportSize({ width: 1280, height: 800 });

    await expect(flyout.dialog).toHaveCount(0);
    await expect(rail.toggle('Training')).toHaveAttribute('aria-expanded', 'true');
    await expect(rail.subtopics).toHaveCount(4);
  });
});

// L2-089 AC1, AC10 and L2-088 AC1, AC6: a topic's page says where the reader is.
test.describe('Member app, a topic page', () => {
  test.use({ viewport: { width: 1280, height: 800 } });

  test(
    'a sub-topic shows its head and tabs, and is current in the popular topics and the menu',
    { tag: '@critical' },
    async ({ page, api }) => {
      await asVisitor(page, api);
      const topic = new WebTopicPage(page);
      const menu = new WebTopicMenu(page);

      await topic.open('strength');

      await expect(topic.headings).toHaveText(['Strength']);
      await expect(topic.tagline).toHaveText('Lifting without the shame: the basics, done well.');
      await expect(topic.parent).toHaveText('Training');
      await expect(topic.parent).toHaveAttribute('href', '/topics/training');
      await expect(topic.tabs('Training topics').getByRole('link')).toHaveText([
        'All Training',
        'Running',
        'Strength',
        'Workouts',
        'Recovery',
      ]);
      await expect(topic.currentTab).toHaveText('Strength');
      await expect(topic.currentPopular).toHaveText('Strength');
      await expect(topic.signIn).toBeVisible();
      await expect(topic.joinFree).toBeVisible();
      await expect(menu.toggle('Training')).toHaveAttribute('aria-expanded', 'true');
      await expect(menu.current).toHaveText('Strength');
      await expect.poll(() => topic.title()).toBe('Strength · Christian Fitness');
    },
  );

  test('a main topic has no parent link and Pros has no tabs', async ({ page, api }) => {
    await asVisitor(page, api);
    const topic = new WebTopicPage(page);
    const menu = new WebTopicMenu(page);

    await topic.open('community');

    await expect(topic.headings).toHaveText(['Community']);
    await expect(topic.parent).toHaveCount(0);
    await expect(topic.currentTab).toHaveText('All Community');
    await expect(topic.currentPopular).toHaveCount(0);
    await expect(menu.current).toHaveText('Community');
    await expect(menu.toggle('Community')).toHaveAttribute('aria-expanded', 'true');

    await menu.link('Pros').click();

    await expect(topic.headings).toHaveText(['Pros']);
    await expect(topic.tabNavs).toHaveCount(0);
    await expect(menu.current).toHaveText('Pros');
  });

  test('following topics opens their branch and leaves the others as the reader set them', async ({
    page,
    api,
  }) => {
    await asVisitor(page, api);
    const topic = new WebTopicPage(page);
    const menu = new WebTopicMenu(page);
    await new WebLandingPage(page).open();
    await menu.toggle('Nutrition').click();

    await topic.popularTopics.getByRole('link', { name: 'Strength' }).click();

    await expect(page).toHaveURL(/\/topics\/strength$/);
    await expect(topic.headings).toHaveText(['Strength']);
    await expect(menu.toggle('Nutrition')).toHaveAttribute('aria-expanded', 'true');
    await expect(menu.toggle('Training')).toHaveAttribute('aria-expanded', 'true');

    await menu.toggle('Nutrition').click();
    await topic.tab('All Training').click();

    await expect(topic.headings).toHaveText(['Training']);
    await expect(menu.current).toHaveText('Training');
    await expect(menu.toggle('Nutrition')).toHaveAttribute('aria-expanded', 'false');

    await menu.link('Latest stories').click();

    await expect(page).toHaveURL(/\/$/);
    await expect(menu.current).toHaveText('Latest stories');
    await expect(menu.toggle('Training')).toHaveAttribute('aria-expanded', 'true');
  });

  test('an address that is no topic shows the not-found view', async ({ page, api }) => {
    await asVisitor(page, api);
    const topic = new WebTopicPage(page);

    await topic.open('faith-and-body');

    await expect(topic.heading).toHaveText('Page not found');
    await expect(topic.popularTopics).toHaveCount(0);
  });
});

// L2-088 AC1, AC2 and L2-061 AC13: a visitor reads a story under the topic navigation.
test.describe('Member app, topic navigation on a story', () => {
  test.use({ viewport: { width: 1280, height: 800 } });

  test(
    'a visitor has the popular topics and the menu beside the story, none of them current',
    { tag: '@critical' },
    async ({ page, api }) => {
      await asVisitor(page, api);
      answerStories(api, [CHURCH_GYM]);
      const story = new WebStoryPage(page);
      const topic = new WebTopicPage(page);
      const menu = new WebTopicMenu(page);

      await story.open(CHURCH_GYM.slug);

      await expect(story.headlines).toHaveText(CHURCH_GYM.headline);
      await expect(story.mastheadSignIn).toBeVisible();
      await expect(story.mastheadJoin).toBeVisible();
      await expect(topic.popularTopics.getByRole('link')).toHaveCount(8);
      await expect(menu.link('Latest stories')).toBeVisible();
      await expect(menu.current).toHaveCount(0);
      await expect(topic.currentPopular).toHaveCount(0);

      await menu.link('Pros').click();

      await expect(topic.headings).toHaveText(['Pros']);
    },
  );

  test('below 1280 px a story opens the flyout, and Latest stories leads home', async ({
    page,
    api,
  }) => {
    await page.setViewportSize({ width: 1024, height: 700 });
    await asVisitor(page, api);
    answerStories(api, [CHURCH_GYM]);
    const flyout = new WebTopicMenuDialog(page);
    const story = new WebStoryPage(page);
    await story.open(CHURCH_GYM.slug);
    await flyout.open();
    await expect(flyout.menu.link('Latest stories')).toBeVisible();

    await flyout.menu.link('Latest stories').click();

    await expect(page).toHaveURL(/\/$/);
    await expect(flyout.dialog).toHaveCount(0);
  });
});

// L2-088 AC7 and L2-008 AC6: a member has the topic navigation on stories and topic pages only.
test.describe('Member app, topic navigation for a member', () => {
  test.beforeEach(async ({ page, api }) => {
    await page.clock.setFixedTime(STORY_NOW);
    answerStoryImages(api);
    answerStories(api, [CHURCH_GYM]);
  });

  test(
    'a member keeps their header on a topic page and gets the topic row and rail, without joining links',
    { tag: '@critical' },
    async ({ page }) => {
      await page.setViewportSize({ width: 1280, height: 800 });
      const topic = new WebTopicPage(page);
      const menu = new WebTopicMenu(page);
      const flyout = new WebTopicMenuDialog(page);

      await topic.open('strength');

      await expect(topic.headings).toHaveText(['Strength']);
      await expect(topic.memberHeader).toBeVisible();
      await expect(topic.memberFooter).toHaveCount(1);
      await expect(topic.currentPopular).toHaveText('Strength');
      await expect(menu.current).toHaveText('Strength');
      await expect(menu.link('Latest stories')).toHaveCount(0);
      await expect(topic.signIn).toHaveCount(0);
      await expect(topic.joinFree).toHaveCount(0);
      await expect(flyout.openMenu).toBeHidden();
    },
  );

  test('on a phone a member opens the menu from the topic row and keeps the bottom bar', async ({
    page,
  }) => {
    await page.setViewportSize({ width: 375, height: 760 });
    const story = new WebStoryPage(page);
    const topic = new WebTopicPage(page);
    const flyout = new WebTopicMenuDialog(page);
    await story.open(CHURCH_GYM.slug);
    await expect(story.memberHeader).toBeVisible();
    await expect(topic.memberTabBar).toBeVisible();
    await expect(story.mastheadSignIn).toHaveCount(0);

    await flyout.open();

    await expect(flyout.menu.link('Latest stories')).toHaveCount(0);
    await flyout.menu.link('Community').click();
    await expect(topic.headings).toHaveText(['Community']);
    await expect(topic.memberHeader).toBeVisible();
    await expect(flyout.dialog).toHaveCount(0);
  });

  test('Home has no topic navigation', async ({ page }) => {
    const home = new WebHomePage(page);
    const topic = new WebTopicPage(page);
    const flyout = new WebTopicMenuDialog(page);

    await page.goto('/home');

    await expect(home.greeting).toBeVisible();
    await expect(topic.popularTopics).toHaveCount(0);
    await expect(flyout.openMenu).toHaveCount(0);
    await expect(flyout.rail).toHaveCount(0);
  });
});

// L2-088 AC8: touch and keyboard, 44 px targets, and no sideways scrolling at 320 px.
test.describe('Member app, topic navigation on a small touch screen', () => {
  test.use({ viewport: { width: 320, height: 640 }, hasTouch: true, isMobile: true });

  for (const [who, member] of [
    ['a visitor', false],
    ['a member', true],
  ] as const) {
    test(`${who} taps through the topics with nothing scrolling the page sideways`, async ({
      page,
      api,
    }) => {
      if (member) await page.clock.setFixedTime(STORY_NOW);
      else await asVisitor(page, api);
      const topic = new WebTopicPage(page);
      const flyout = new WebTopicMenuDialog(page);

      await topic.open('mental-health');

      await expect(topic.headings).toHaveText(['Mental Health']);
      expect(await topic.overflowsHorizontally()).toBe(false);
      expect(await topic.scrollsSideways(topic.popularTopics)).toBe(true);
      expect(await topic.scrollsSideways(topic.tabNavs)).toBe(true);
      expect(await topic.smallTargets(topic.popularTopics.getByRole('link'))).toEqual([]);
      expect(await topic.smallTargets(topic.head.getByRole('link'))).toEqual([]);
      expect(await topic.smallTargets(flyout.openMenu)).toEqual([]);

      await flyout.openMenu.tap();

      await expect(flyout.closeMenu).toBeFocused();
      await flyout.menu.toggle('Life Stages').tap();
      await expect(flyout.menu.link('Seniors')).toBeVisible();
      const targets = flyout.dialog.locator('a:visible, button:visible');
      expect(await topic.smallTargets(targets)).toEqual([]);
      expect(await topic.overflowsHorizontally()).toBe(false);

      // By keyboard: Space opens a branch, Enter follows a link.
      await flyout.menu.toggle('Nutrition').focus();
      await page.keyboard.press('Space');
      await flyout.menu.link('Fasting').focus();
      await page.keyboard.press('Enter');

      await expect(topic.headings).toHaveText(['Fasting']);
      await expect(flyout.dialog).toHaveCount(0);
    });
  }
});
