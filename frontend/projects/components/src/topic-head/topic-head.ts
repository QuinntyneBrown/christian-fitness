import { Component, input, output } from '@angular/core';
import { isPlainClick } from '../link/plain-click';

/** One tab of a topic's head: "All <main topic>" or a sub-topic. */
export interface TopicHeadTab {
  label: string;
  href: string;
  current: boolean;
}

/** The link from a sub-topic up to its main topic. */
export interface TopicHeadParent {
  name: string;
  href: string;
}

/**
 * The design system's topic head (docs/design-system/components/topic-head.html; block
 * `topic-head`): on a sub-topic a link to its main topic, the page's one `h1`, a sentence, and
 * the main topic's tabs, a `nav` named by `tabsLabel` that scrolls inside itself (L2-089 AC1,
 * AC11). With no tabs it is `topic-head--plain`. A plain click on a link emits `navigate`; any
 * other click is the browser's. Every word is rendered as text.
 */
@Component({
  selector: 'cf-topic-head',
  templateUrl: './topic-head.html',
  styleUrl: './topic-head.scss',
})
export class TopicHead {
  readonly heading = input.required<string>();
  readonly tagline = input.required<string>();
  readonly parent = input<TopicHeadParent | null>(null);
  readonly tabs = input<readonly TopicHeadTab[]>([]);
  readonly tabsLabel = input('');

  readonly navigate = output<string>();

  protected follow(event: MouseEvent, href: string): void {
    if (!isPlainClick(event)) return;
    event.preventDefault();
    this.navigate.emit(href);
  }
}
