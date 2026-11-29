import { signal } from '@angular/core';
import type { TopicMenuState } from '@cf/api';
import { MAIN_TOPICS, mainTopicOf } from './topics';

/** The open branches in memory, lost on reload: at most the main topics that have sub-topics. */
export class TopicMenuStore implements TopicMenuState {
  private readonly branches = signal<ReadonlySet<string>>(new Set());
  readonly open = this.branches.asReadonly();

  toggle(slug: string): void {
    if (!hasBranch(slug)) return;
    const next = new Set(this.branches());
    if (!next.delete(slug)) next.add(slug);
    this.branches.set(next);
  }

  showPage(topicSlug: string | null): void {
    const main = mainTopicOf(topicSlug)?.slug;
    if (!main || !hasBranch(main) || this.branches().has(main)) return;
    this.branches.set(new Set([...this.branches(), main]));
  }
}

function hasBranch(slug: string): boolean {
  return MAIN_TOPICS.some((topic) => topic.slug === slug && topic.subtopics.length > 0);
}
