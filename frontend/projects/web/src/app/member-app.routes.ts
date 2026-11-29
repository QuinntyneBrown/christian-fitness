import type { CanMatchFn, ResolveFn, Routes } from '@angular/router';
import { TOPIC_MENU_STATE } from '@cf/api';
import {
  eventLinkGuard,
  type HoldsUnsavedChanges,
  mayLeave,
  memberAuthGuard,
  redirectSignedInGuard,
  signedOutGuard,
  TopicMenuStore,
  topicOf,
} from '@cf/domain';

/**
 * Every route is lazy (AGENTS.md, "Lazy loading and memory"; L2-035 AC2) and has a title, so the
 * router sets the document title on every navigation (L2-038 AC6). The wildcard comes last.
 */
const titled = (page: string) => `${page} · Christian Fitness`;
const eventChat = () => import('./pages/event-chat/event-chat-page');
const offline = () => import('./pages/offline/offline-page');
const story = () => import('./pages/story/story-page');
const memberProfile = () => import('./pages/member-profile/member-profile-page');
const topic = () => import('./pages/topic/topic-page');
// An address that names no topic matches no topic route, so the wildcard's not-found view shows
// (L2-089 AC10).
const knownTopic: CanMatchFn = (_route, segments) => topicOf(segments[1]?.path ?? null) !== null;
const topicTitle: ResolveFn<string> = (route) => titled(topicOf(route.paramMap.get('slug'))!.name);

const pages: Routes = [
  {
    path: '',
    pathMatch: 'full',
    title: 'Christian Fitness',
    canActivate: [redirectSignedInGuard],
    loadComponent: () => import('./pages/landing/landing-page'),
  },
  {
    path: 'join',
    title: titled('Join'),
    loadComponent: () => import('./pages/join/join-page'),
  },
  {
    path: 'sign-in',
    title: titled('Sign in'),
    loadComponent: () => import('./pages/sign-in/sign-in-page'),
  },
  {
    path: 'forgot-password',
    title: titled('Forgot password'),
    loadComponent: () => import('./pages/forgot-password/forgot-password-page'),
  },
  {
    // The emailed link: the token rides in the fragment, which the page reads and drops (ADR 0014).
    path: 'reset-password',
    title: titled('Reset password'),
    loadComponent: () => import('./pages/reset-password/reset-password-page'),
  },
  {
    // A claim link opened signed out: the listing's name, Sign in and Join (L2-078 AC4; ADR 0092).
    // With a session it does not match, and the shell's child of the same address opens.
    path: 'claim/:token',
    title: titled('Claim a listing'),
    canMatch: [signedOutGuard],
    loadComponent: () => import('./pages/claim-listing/claim-sign-in-page'),
  },
  {
    // A published story for a visitor, under the masthead (L2-061 AC13; ADR 0105). With a session
    // it does not match, and the shell's child of the same address opens.
    path: 'stories/:slug',
    title: titled('Story'),
    canMatch: [signedOutGuard],
    data: { masthead: true },
    loadComponent: story,
  },
  {
    // A topic's page for a visitor, under the topic navigation (L2-089; ADR 0126).
    path: 'topics/:slug',
    title: topicTitle,
    canMatch: [knownTopic, signedOutGuard],
    data: { visitor: true },
    loadComponent: topic,
  },
  {
    // A member's profile for a visitor, under the masthead: an Anyone profile, or the not-found
    // view (L2-065 AC13; ADR 0075). With a session it does not match, and the shell's child of the
    // same address opens under the visibility rules.
    path: 'members/:id',
    title: titled('Member'),
    canMatch: [signedOutGuard],
    data: { visitor: true },
    loadComponent: memberProfile,
  },
  {
    // The newsletter and the feeds, for members and visitors alike, outside the shell (L2-057;
    // ADR 0110). An emailed link opens it with its token in the fragment.
    path: 'subscribe',
    title: titled('Subscribe'),
    loadComponent: () => import('./pages/subscribe/subscribe-page'),
  },
  {
    // The latest sent issue of the newsletter, for anyone, outside the shell (journey 29; L2-059).
    path: 'newsletter',
    title: titled('The Abundant Weekly'),
    loadComponent: () => import('./pages/newsletter/newsletter-page'),
  },
  {
    // One sent issue by its number.
    path: 'newsletter/:number',
    title: titled('The Abundant Weekly'),
    loadComponent: () => import('./pages/newsletter/newsletter-page'),
  },
  {
    // An event link from a Community Pick: a member goes on to the event, a visitor to Join and
    // back to it (L2-072 AC9; ADR 0098). It has no screen of its own.
    path: 'e/:id',
    canActivate: [eventLinkGuard],
    children: [],
  },
  {
    // Every member route is a child of the shell, which opens only with a session (ADR 0009).
    path: '',
    canActivate: [memberAuthGuard],
    loadComponent: () => import('./shell/member-shell'),
    children: [
      {
        // A stand-in until slice 13.1 (ADR 0007).
        path: 'home',
        title: titled('Home'),
        loadComponent: () => import('./pages/home/home-page'),
      },
      {
        // The published events that have not started, paged (L2-009; ADR 0027).
        path: 'events',
        title: titled('Events'),
        loadComponent: () => import('./pages/events/events-page'),
      },
      {
        // One series with its sessions, sign-up panel and host (L2-051; ADR 0096).
        path: 'events/series/:id',
        title: titled('Event series'),
        loadComponent: () => import('./pages/event-series/event-series-page'),
      },
      {
        // A series' one group chat: the chat page in its series form (L2-052 AC2; ADR 0101).
        path: 'events/series/:id/chat',
        title: titled('Group chat'),
        data: { series: true },
        loadComponent: eventChat,
      },
      {
        // One published event in full (L2-010; ADR 0031).
        path: 'events/:id',
        title: titled('Event'),
        loadComponent: () => import('./pages/event-detail/event-detail-page'),
      },
      {
        // The directory: published listings by kind, with kind chips and a search (L2-054; ADR 0082).
        path: 'directory',
        title: titled('Directory'),
        loadComponent: () => import('./pages/directory/directory-page'),
      },
      {
        // A member suggests someone, or themselves, for the directory (L2-062; ADR 0086).
        path: 'directory/suggest',
        title: titled('Suggest a listing'),
        loadComponent: () => import('./pages/suggest-listing/suggest-listing-page'),
      },
      {
        // A claim link opened with a session: the listing as it will appear, Publish or This isn't me (L2-078; ADR 0092).
        path: 'claim/:token',
        title: titled('Claim a listing'),
        loadComponent: () => import('./pages/claim-listing/claim-listing-page'),
      },
      {
        // One published listing's profile (L2-055; ADR 0087).
        path: 'directory/:id',
        title: titled('Listing'),
        loadComponent: () => import('./pages/listing-profile/listing-profile-page'),
      },
      {
        // Services: so far the heading and "Apply to be listed" (L2-026; ADR 0000); the list is slice 16.1.
        path: 'services',
        title: titled('Services'),
        loadComponent: () => import('./pages/services/services-page'),
      },
      {
        // One professional's listing in full: below LG a row on Services opens it (L2-013 AC4; ADR 0052).
        path: 'services/:id',
        title: titled('Professional'),
        loadComponent: () => import('./pages/service-detail/service-detail-page'),
      },
      {
        // An event's group chat, for the members registered for it (L2-016; ADR 0039).
        path: 'events/:id/chat',
        title: titled('Group chat'),
        loadComponent: eventChat,
      },
      {
        // The member's conversations, newest first, with unread counts (L2-015; ADR 0042).
        path: 'messages',
        title: titled('Messages'),
        loadComponent: () => import('./pages/messages/messages-page'),
      },
      {
        // A private conversation with a member: the chat page in its direct form (L2-014; ADR 0043).
        path: 'messages/:id',
        title: titled('Direct message'),
        data: { direct: true },
        loadComponent: eventChat,
      },
      {
        // Another member's public profile (L2-005 AC3; ADR 0038).
        path: 'members/:id',
        title: titled('Member'),
        loadComponent: memberProfile,
      },
      {
        // The member's in-app inbox, opened from the bell (ADR 0068, ADR 0083).
        path: 'notifications',
        title: titled('Notifications'),
        loadComponent: () => import('./pages/notifications/notifications-page'),
      },
      {
        // A published story for a member, under the member navigation (L2-061 AC13; ADR 0105).
        path: 'stories/:slug',
        title: titled('Story'),
        loadComponent: story,
      },
      {
        // A topic's page for a member, under the member navigation (L2-088 AC7).
        path: 'topics/:slug',
        title: topicTitle,
        canMatch: [knownTopic],
        loadComponent: topic,
      },
      {
        // What the member is sent and notified of, saved together (journey 33; L2-064). Leaving
        // with unsaved changes asks first.
        path: 'preferences',
        title: titled('Preferences'),
        canDeactivate: [
          (screen: HoldsUnsavedChanges) =>
            mayLeave(screen, (question) => globalThis.confirm(question)),
        ],
        loadComponent: () => import('./pages/preferences/preferences-page'),
      },
      {
        // The emailed link to a member's own data (L2-066 AC2; ADR 0117): signed in first.
        path: 'preferences/download/:id',
        title: titled('Download your data'),
        loadComponent: () => import('./pages/download/download-page'),
      },
      {
        // Send feedback, about the page in the address (L2-063; ADR 0109).
        path: 'feedback',
        title: titled('Send feedback'),
        loadComponent: () => import('./pages/feedback/feedback-page'),
      },
      {
        // The signed-in member's own profile (L2-005; ADR 0015).
        path: 'profile',
        title: titled('Profile'),
        loadComponent: () => import('./pages/profile/profile-page'),
      },
    ],
  },
  {
    path: 'offline',
    title: titled("You're offline"),
    loadComponent: offline,
  },
  {
    path: 'server-error',
    title: titled('Something went wrong'),
    loadComponent: () => import('./pages/server-error/server-error-page'),
  },
  {
    path: '**',
    title: titled('Page not found'),
    loadComponent: () => import('./pages/not-found/not-found-page'),
  },
];

// One parent without a component holds every page, so the news pages of the visitor routes and of
// the member shell, which are siblings, share the topic menu's open branches (L2-088 AC6). It is
// bound here, not in app.config.ts, to stay out of the initial bundle.
const routes: Routes = [
  {
    path: '',
    providers: [{ provide: TOPIC_MENU_STATE, useClass: TopicMenuStore }],
    children: pages,
  },
];

export default routes;
