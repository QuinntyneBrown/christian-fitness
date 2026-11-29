import { InjectionToken, type Signal } from '@angular/core';

/** Which branches of the topic menu are open, shared by the rail and the flyout (L2-088 AC6). */
export interface TopicMenuState {
  /** The slugs of the open main topics. */
  readonly open: Signal<ReadonlySet<string>>;
  /** Shows or hides a main topic's sub-topics. */
  toggle(slug: string): void;
  /** Opens the branch that is, or holds, the page's topic and leaves the others as they are. */
  showPage(topicSlug: string | null): void;
}

/** Binds {@link TopicMenuState}; one parent route of the member app provides it. */
export const TOPIC_MENU_STATE = new InjectionToken<TopicMenuState>('TOPIC_MENU_STATE');
