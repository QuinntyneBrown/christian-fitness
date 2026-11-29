import type { DialogRef } from '@angular/cdk/dialog';
import {
  booleanAttribute,
  Component,
  computed,
  DestroyRef,
  inject,
  Injector,
  input,
  type OnChanges,
  signal,
} from '@angular/core';
import { Router } from '@angular/router';
import { TOPIC_MENU_STATE } from '@cf/api';
import { Masthead, TopicMenu } from '@cf/components';
import { popularTopicLinks, topicHref, topicMenuBranches } from '@cf/domain';
import type {
  TopicMenuDialog,
  TopicMenuDialogResult,
} from '../dialogs/topic-menu/topic-menu-dialog';

/** The width from which the rail shows and the flyout does not (L2-088 AC2). */
const RAIL = '(min-width: 80rem)';

/**
 * The chrome of the news pages (L2-088): the topics masthead, or a member's topic row, and the
 * topic menu as a rail from 1280 px beside the page projected into it. A page gives its topic,
 * which marks it current and opens its branch, or says "Latest stories" is current. It is part of
 * each page's lazy chunk, so the member shell and the initial bundle gain none of it.
 *
 * "Open menu" loads and opens the flyout. It closes when the window widens to the rail, and with
 * the page.
 */
@Component({
  selector: 'cf-topic-frame',
  imports: [Masthead, TopicMenu],
  templateUrl: './topic-frame.html',
  styleUrl: './topic-frame.scss',
})
export class TopicFrame implements OnChanges {
  private readonly router = inject(Router);
  private readonly injector = inject(Injector);
  private readonly destroyRef = inject(DestroyRef);
  /** The open flyout; `true` while its code loads, so one press opens one. */
  private dialog: DialogRef<TopicMenuDialogResult, TopicMenuDialog> | true | null = null;
  protected readonly menu = inject(TOPIC_MENU_STATE);

  /** The slug of the page's topic; none on the front page or a story. */
  readonly topic = input<string | null>(null);
  readonly member = input(false, { transform: booleanAttribute });
  readonly latestCurrent = input(false, { transform: booleanAttribute });

  protected readonly branches = topicMenuBranches();
  protected readonly menuOpen = signal(false);
  protected readonly popular = computed(() => popularTopicLinks(this.topic()));
  protected readonly currentHref = computed(() => {
    const topic = this.topic();
    if (topic) return topicHref(topic);
    return this.latestCurrent() ? '/' : null;
  });

  constructor() {
    const rail = matchMedia(RAIL);
    const widened = () => {
      if (rail.matches) this.closeMenu();
    };
    rail.addEventListener('change', widened);
    this.destroyRef.onDestroy(() => {
      rail.removeEventListener('change', widened);
      this.closeMenu();
    });
  }

  ngOnChanges(): void {
    this.menu.showPage(this.topic());
  }

  protected go(href: string): void {
    void this.router.navigateByUrl(href);
  }

  protected async openMenu(): Promise<void> {
    if (this.dialog) return;
    this.dialog = true;
    const { openTopicMenuDialog } = await import('../dialogs/topic-menu/topic-menu-dialog');
    if (this.destroyRef.destroyed) return;
    const dialog = openTopicMenuDialog(this.injector, {
      currentHref: this.currentHref(),
      member: this.member(),
    });
    this.dialog = dialog;
    this.menuOpen.set(true);
    dialog.closed.subscribe((href) => {
      this.dialog = null;
      if (this.destroyRef.destroyed) return;
      this.menuOpen.set(false);
      if (href) this.go(href);
    });
  }

  private closeMenu(): void {
    if (this.dialog && this.dialog !== true) this.dialog.close();
  }
}
