import type { Locator, Page } from '@playwright/test';
import { WebTopicMenu } from './topic-menu';

/** The topic menu's flyout and the button that opens it (L2-088 AC2, AC3). Owns their selectors. */
export class WebTopicMenuDialog {
  readonly openMenu: Locator;
  readonly dialog: Locator;
  readonly closeMenu: Locator;
  readonly lockup: Locator;
  readonly menu: WebTopicMenu;
  readonly rail: Locator;

  constructor(private readonly page: Page) {
    // By class: while the modal is open the button is hidden from assistive technology.
    this.openMenu = page.locator('.masthead__menu button');
    this.dialog = page.getByRole('dialog', { name: 'All topics' });
    this.closeMenu = this.dialog.getByRole('button', { name: 'Close menu' });
    this.lockup = this.dialog.getByRole('link', { name: 'Christian Fitness' });
    this.menu = new WebTopicMenu(page, this.dialog);
    this.rail = page.locator('.site__rail');
  }

  async open(): Promise<void> {
    await this.openMenu.click();
    await this.closeMenu.waitFor();
  }

  /** Clicks the scrim, right of the panel. */
  async clickScrim(): Promise<void> {
    const { width, height } = this.page.viewportSize()!;
    await this.page.mouse.click(width - 10, height / 2);
  }

  /** Whether the focused element is inside the dialog. */
  focusInside(): Promise<boolean> {
    return this.dialog.evaluate((dialog) => dialog.contains(document.activeElement));
  }

  /** The panel's left edge and width. */
  async panel(): Promise<{ x: number; width: number }> {
    const box = (await this.dialog.locator('.drawer').boundingBox())!;
    return { x: Math.round(box.x), width: Math.round(box.width) };
  }
}
