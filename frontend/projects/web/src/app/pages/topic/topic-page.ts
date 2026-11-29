import { Component, computed, inject } from '@angular/core';
import { toSignal } from '@angular/core/rxjs-interop';
import { ActivatedRoute, Router } from '@angular/router';
import { Footer, SkipLink, TopicHead } from '@cf/components';
import { topicHref, topicOf, topicTabs } from '@cf/domain';
import { TopicFrame } from '../../topic-frame/topic-frame';

/**
 * A topic's page at `/topics/:slug` (L2-089 AC1; mock `docs/mocks/pages/topic-landing/`): so far
 * its head under the topic navigation. Its stories come with story topics (L2-087). The routes
 * match only a known topic, so an unknown one is the not-found view (AC10).
 *
 * Routed twice (L2-088 AC7): for a visitor (route data `visitor`) under the masthead, and inside
 * the member shell for a member.
 */
@Component({
  selector: 'cf-topic-page',
  imports: [Footer, SkipLink, TopicFrame, TopicHead],
  templateUrl: './topic-page.html',
})
export default class TopicPage {
  private readonly route = inject(ActivatedRoute);
  private readonly router = inject(Router);
  private readonly params = toSignal(this.route.paramMap);

  protected readonly visitor = this.route.snapshot.data['visitor'] === true;
  protected readonly view = computed(() => {
    // The page stays while only the slug changes, so everything follows it.
    const topic = topicOf(this.params()?.get('slug') ?? null)!;
    const main = topic.parent ? topicOf(topic.parent)! : null;
    return {
      topic,
      parent: main ? { name: main.name, href: topicHref(main.slug) } : null,
      tabs: topicTabs(topic.slug),
      tabsLabel: `${(main ?? topic).name} topics`,
    };
  });

  protected go(href: string): void {
    void this.router.navigateByUrl(href);
  }
}
