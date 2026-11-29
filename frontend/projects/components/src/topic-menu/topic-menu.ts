import { booleanAttribute, Component, input, output } from '@angular/core';
import { isPlainClick } from '../link/plain-click';

/** One link of the topic menu. */
export interface TopicMenuLink {
  name: string;
  href: string;
}

/** One main topic of the menu with its sub-topics; none draws no button (Pros). */
export interface TopicMenuBranch extends TopicMenuLink {
  slug: string;
  subtopics: readonly TopicMenuLink[];
}

let nextId = 0;

/**
 * The design system's topic menu (docs/design-system/components/topic-menu.html; block
 * `topic-menu`): the `nav` named "All topics" that reaches every topic, as the rail or inside the
 * flyout. "Latest stories" (not for a member, whose `/` is Home), "Topics" over the main topics,
 * then the newsletter and Subscribe links. A main topic's name is a link; the button beside it,
 * "<topic> sub-topics", only shows or hides its sub-topics and emits `branchToggled` (L2-088 AC5).
 * A plain click on a link emits `navigate`; any other click is the browser's. Names are rendered
 * as text.
 */
@Component({
  selector: 'cf-topic-menu',
  templateUrl: './topic-menu.html',
  styleUrl: './topic-menu.scss',
})
export class TopicMenu {
  readonly topics = input.required<readonly TopicMenuBranch[]>();
  /** The address of the page showing, marked `aria-current="page"`. */
  readonly currentHref = input<string | null>(null);
  /** The slugs of the main topics showing their sub-topics. */
  readonly open = input<ReadonlySet<string>>(new Set<string>());
  readonly member = input(false, { transform: booleanAttribute });

  readonly branchToggled = output<string>();
  /** A plain click on a link, with its address. */
  readonly navigate = output<string>();

  /** The rail and the flyout show at once, so their ids differ. */
  protected readonly id = `cf-topic-menu-${nextId++}`;

  protected current(href: string): 'page' | null {
    return this.currentHref() === href ? 'page' : null;
  }

  protected follow(event: MouseEvent, href: string): void {
    if (!isPlainClick(event)) return;
    event.preventDefault();
    this.navigate.emit(href);
  }
}
