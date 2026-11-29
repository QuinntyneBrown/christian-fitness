import { NgTemplateOutlet } from '@angular/common';
import { booleanAttribute, Component, computed, input, output } from '@angular/core';
import { BrandLockup } from '../brand-lockup/brand-lockup';
import { Button } from '../button/button';
import { IconButton } from '../button/icon-button';
import { isPlainClick } from '../link/plain-click';

/** One link of the masthead's popular topics. */
export interface MastheadTopic {
  label: string;
  href: string;
  /** The topic of the page showing: `aria-current="page"`. */
  current: boolean;
}

/**
 * The design system's masthead (docs/design-system/components/masthead.html; blocks `masthead`,
 * `section-nav`): the sticky header of a public news page. The bar holds the lockup, a ghost
 * "Sign in" (hidden below 640 px) and a primary "Join free". With topics it is
 * `masthead--topics`: "Open menu" (below 1280 px) emits `menuRequested`, and a second row, the
 * nav labelled "Popular topics", lists them in order, the current one `aria-current="page"`, and
 * scrolls sideways inside itself (L2-088 AC1, AC2). `member` is `masthead--member`: that row
 * alone, led by the Menu button, under the member header. A plain click on a topic emits
 * `navigate` with its address; any other click is the browser's. Every text is rendered as text.
 */
@Component({
  selector: 'cf-masthead',
  imports: [BrandLockup, Button, IconButton, NgTemplateOutlet],
  templateUrl: './masthead.html',
  styleUrl: './masthead.scss',
})
export class Masthead {
  readonly homeHref = input('/');
  readonly signInHref = input('/sign-in');
  readonly joinHref = input('/join');
  /**
   * The plain variant (`masthead--plain`; ADR 0110): Subscribe's bar scrolls away with the page,
   * and its actions give way to one "Back to news" leading here.
   */
  readonly backHref = input<string>();
  /** The popular topics, in order; none draws the bar alone (a member's profile). */
  readonly topics = input<readonly MastheadTopic[]>([]);
  readonly member = input(false, { transform: booleanAttribute });
  /** Whether the topic menu this bar opens is showing. */
  readonly menuOpen = input(false);

  /** A plain click on a topic, with its address. */
  readonly navigate = output<string>();
  readonly menuRequested = output<void>();

  protected readonly classes = computed(() => {
    const classes = ['masthead'];
    if (this.topics().length) classes.push('masthead--topics');
    if (this.backHref()) classes.push('masthead--plain');
    return classes.join(' ');
  });

  protected follow(event: MouseEvent, href: string): void {
    if (!isPlainClick(event)) return;
    event.preventDefault();
    this.navigate.emit(href);
  }
}
