import type { Locator, Page } from '@playwright/test';

/**
 * The topic menu (L2-088), as the rail shows it or, given the flyout's dialog as `within`, as the
 * flyout does. Owns the menu's selectors.
 */
export class WebTopicMenu {
  readonly nav: Locator;
  readonly current: Locator;
  readonly heading: Locator;
  readonly mainTopics: Locator;
  readonly toggles: Locator;
  readonly subtopics: Locator;
  readonly moreLinks: Locator;

  constructor(page: Page, within?: Locator) {
    this.nav = (within ?? page.locator('.site__rail')).getByRole('navigation', {
      name: 'All topics',
    });
    this.current = this.nav.locator('[aria-current="page"]');
    this.heading = this.nav.locator('.topic-menu__heading');
    this.mainTopics = this.nav.locator('.topic-menu__row .topic-menu__link');
    this.toggles = this.nav.locator('.topic-menu__toggle');
    this.subtopics = this.nav.locator('.topic-menu__sublink:visible');
    this.moreLinks = this.nav.locator('.topic-menu__more .topic-menu__link');
  }

  link(name: string): Locator {
    return this.nav.getByRole('link', { name, exact: true });
  }

  toggle(topic: string): Locator {
    return this.nav.getByRole('button', { name: `${topic} sub-topics`, exact: true });
  }

  /** Each toggle's name, in order. */
  toggleNames(): Promise<(string | null)[]> {
    return this.toggles.evaluateAll((buttons) =>
      buttons.map((button) => button.getAttribute('aria-label')),
    );
  }

  /** The rail's top edge after scrolling the page to its end. */
  async topAfterScrolling(): Promise<number> {
    await this.nav.page().evaluate(() => window.scrollTo(0, document.documentElement.scrollHeight));
    return this.nav.evaluate((nav) =>
      Math.round(nav.parentElement!.closest('.site__rail')!.getBoundingClientRect().top),
    );
  }
}
