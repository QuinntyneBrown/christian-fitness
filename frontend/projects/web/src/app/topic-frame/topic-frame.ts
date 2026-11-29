import {
  booleanAttribute,
  Component,
  computed,
  inject,
  input,
  type OnChanges,
} from '@angular/core';
import { Router } from '@angular/router';
import { TOPIC_MENU_STATE } from '@cf/api';
import { Masthead, TopicMenu } from '@cf/components';
import { popularTopicLinks, topicHref, topicMenuBranches } from '@cf/domain';

/**
 * The chrome of the news pages (L2-088): the topics masthead, or a member's topic row, and the
 * topic menu as a rail from 1280 px beside the page projected into it. A page gives its topic,
 * which marks it current and opens its branch, or says "Latest stories" is current. It is part of
 * each page's lazy chunk, so the member shell and the initial bundle gain none of it.
 */
@Component({
  selector: 'cf-topic-frame',
  imports: [Masthead, TopicMenu],
  templateUrl: './topic-frame.html',
  styleUrl: './topic-frame.scss',
})
export class TopicFrame implements OnChanges {
  private readonly router = inject(Router);
  protected readonly menu = inject(TOPIC_MENU_STATE);

  /** The slug of the page's topic; none on the front page or a story. */
  readonly topic = input<string | null>(null);
  readonly member = input(false, { transform: booleanAttribute });
  readonly latestCurrent = input(false, { transform: booleanAttribute });

  protected readonly branches = topicMenuBranches();
  protected readonly popular = computed(() => popularTopicLinks(this.topic()));
  protected readonly currentHref = computed(() => {
    const topic = this.topic();
    if (topic) return topicHref(topic);
    return this.latestCurrent() ? '/' : null;
  });

  ngOnChanges(): void {
    this.menu.showPage(this.topic());
  }

  protected go(href: string): void {
    void this.router.navigateByUrl(href);
  }
}
