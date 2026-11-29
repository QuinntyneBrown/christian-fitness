import type { Locator, Page } from '@playwright/test';
import { ErrorScreen } from '../shared/error-screen';

/**
 * The member app's topic page at `/topics/:slug` (mock `docs/mocks/pages/topic-landing/`): the
 * topic head with its parent link, name, description and tabs, under the topic navigation. Owns
 * the selectors of that screen; the not-found view is read through {@link ErrorScreen}.
 */
export class WebTopicPage extends ErrorScreen {
  readonly masthead: Locator;
  readonly signIn: Locator;
  readonly joinFree: Locator;
  readonly popularTopics: Locator;
  readonly currentPopular: Locator;
  readonly head: Locator;
  readonly headings: Locator;
  readonly parent: Locator;
  readonly tagline: Locator;
  readonly tabNavs: Locator;
  readonly currentTab: Locator;
  /** The signed-in member's header, bottom bar and footer. */
  readonly memberHeader: Locator;
  readonly memberFooter: Locator;
  readonly memberTabBar: Locator;

  constructor(page: Page) {
    super(page);
    this.masthead = page.locator('.masthead');
    this.signIn = this.masthead.getByRole('link', { name: 'Sign in' });
    this.joinFree = this.masthead.getByRole('link', { name: 'Join free' });
    this.popularTopics = page.getByRole('navigation', { name: 'Popular topics' });
    this.currentPopular = this.popularTopics.locator('[aria-current="page"]');
    this.head = page.locator('.topic-head');
    this.headings = page.getByRole('heading', { level: 1 });
    this.parent = this.head.locator('.topic-head__parent');
    this.tagline = this.head.locator('.topic-head__tagline');
    this.tabNavs = this.head.getByRole('navigation');
    this.currentTab = this.tabNavs.locator('[aria-current="page"]');
    this.memberHeader = page.locator('.app-header');
    this.memberFooter = page.getByRole('contentinfo');
    this.memberTabBar = page.locator('.tab-bar');
  }

  /** The tabs' navigation by its name, "<main topic> topics". */
  tabs(name: string): Locator {
    return this.head.getByRole('navigation', { name, exact: true });
  }

  tab(name: string): Locator {
    return this.tabNavs.getByRole('link', { name, exact: true });
  }

  /** Whether the page is wider than the viewport. */
  overflowsHorizontally(): Promise<boolean> {
    return this.page.evaluate(
      () => document.documentElement.scrollWidth > document.documentElement.clientWidth,
    );
  }

  /** Whether a row holds more than it shows, so it scrolls inside itself. */
  scrollsSideways(row: Locator): Promise<boolean> {
    return row.evaluate((element) => element.scrollWidth > element.clientWidth);
  }

  /** The names of the targets under 44 × 44 px. */
  smallTargets(targets: Locator): Promise<string[]> {
    return targets.evaluateAll((elements) =>
      elements
        .filter((element) => {
          const { width, height } = element.getBoundingClientRect();
          return Math.round(width) < 44 || Math.round(height) < 44;
        })
        .map((element) => element.getAttribute('aria-label') ?? element.textContent!.trim()),
    );
  }

  async open(slug: string): Promise<void> {
    await this.page.goto(`/topics/${slug}`);
  }
}
