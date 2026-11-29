# Navigate topics

## Overview

The front page, topic pages and stories share one way around the community's news (`L1-024`). A
header row offers the popular topics and search. A _topic menu_ reaches every topic. This feature
is that navigation, for visitors and for signed-in members (mocks `docs/mocks/pages/landing/`,
`pages/topic-landing/`, `pages/story/` and `dialogs/topic-menu/`). It is **built**, with two
parts waiting on other features. The search button comes with `search-site` (`L2-090`): until then
the row has none, because a button that opens nothing would report a panel that is not there. A
story opens no branch until stories are filed under topics (`file-stories-by-topic`, `L2-087`).
A topic page so far shows its head only.
[ADR 0126](../../../adr/0126-topics-replace-sections-and-site-search.md) records the decisions.

- **masthead** — header of a public news page: the lockup, "Sign in", "Join free" and the topic row
- **topic row** — the popular topics, which scroll sideways, and the search button outside the
  scrolling part
- **member topic row** — the topic row alone, under the member header, led by the Menu button
- **topic menu** — the list of "Latest stories", every topic and the two newsletter links
- **rail** — the topic menu as a column at the left of a window at least 1280 px wide
- **flyout** — the topic menu in a modal dialog from the left, in a narrower window
- **branch** — one main topic with its sub-topics, open or closed in the menu

## Description

### Which pages carry it

| Page                                  | Visitor                      | Signed-in member              |
| ------------------------------------- | ---------------------------- | ----------------------------- |
| Front page `/`                        | Masthead, rail or flyout     | Redirected to Home (`L2-001` AC8) |
| Topic page `/topics/<slug>`           | Masthead, rail or flyout     | Member topic row, rail or flyout |
| Story `/stories/<slug>`               | Masthead, rail or flyout     | Member topic row, rail or flyout |

No other member screen has it (`L2-008` AC6).

### Where it is composed

- **`TopicFrame`** (new, Member web app) — wraps a routed page's content with the masthead or the
  member topic row, the rail, the search panel and the page itself as projected content. Its inputs
  are the page's topic slug (none on the front page), whether the reader is a member, and whether
  "Latest stories" is current. `LandingPage`, `StoryPage` and the new `TopicPage` use it. It is
  part of each page's lazy chunk. `MemberShell` does not change, and the initial bundle gains none
  of the navigation.
- The member's header, tab bar and footer stay in `MemberShell`. No primary destination is current
  on a story or a topic page. The footer therefore runs below the rail and the page together; the
  mock draws it beside the rail.

### Masthead and topic row

- **`Masthead`** (`cf-masthead`, library) — takes `topics` (it took `sections`): label,
  address and whether it is current. The row is a `nav` named "Popular topics" (it was
  "Sections"). A new `member` input draws the design system's `masthead--member` variant: the topic
  row alone, with no lockup, "Sign in" or "Join free". The "Open menu" button emits
  `menuRequested`. The search button is designed, to come with `L2-090`: named "Search" or "Close
  search", it carries `aria-expanded`, emits `searchToggled` and sits outside the scrolling row. A
  popular topic matching the page's topic has `aria-current="page"` and an underline, so colour is
  not the only mark. `MastheadSection` becomes `MastheadTopic`.
- The masthead stays at the top while the page scrolls. The member topic row sticks under the app
  header.
- Subscribe keeps the plain variant, which has no topics. The visitor's member profile
  (`member-profile/view-profile`) keeps the bar without a topic row, because `L2-088` does not
  name that page.

### Topic menu

- **`TopicMenu`** (`components/src/topic-menu/`, `cf-topic-menu`, block `topic-menu`) — a
  `nav` named "All topics". Inputs: the main topics with their sub-topics, the current address, the
  open branches and whether the reader is a member. It holds, in order: "Latest stories" (visitors
  only); the heading "Topics" over the seven main topics; "The Abundant Weekly", to `/newsletter`;
  and "Subscribe & RSS", to `/subscribe#rss`. A main topic's name is a link. Beside it, a button
  named "<topic> sub-topics" with `aria-expanded` and `aria-controls` shows or hides its
  sub-topics; pressing it navigates nowhere and keeps focus. Pros has no button. Outputs:
  `branchToggled` and `navigate` (plain clicks only; a modified click is the browser's). Names are
  rendered as text.
- **`TopicMenuState` / `TOPIC_MENU_STATE`** (contract and token in the api library, as every
  contract is; `TopicMenuStore` in the domain library implements it) — the
  open branches, `toggle(slug)` and `showPage(topicSlug)`. `showPage` opens the branch that is, or
  holds, the page's topic and leaves the others as the reader set them (`L2-088` AC6). A story
  passes its filed main topic. The state holds at most seven slugs in memory and is lost on reload.
  The rail and the flyout of every page share it, across the visitor routes and the member shell,
  which are siblings. It is therefore bound on one parent route without a component that holds them
  all, in the lazily loaded `member-app.routes.ts`. Route providers outlive a visit to one page,
  which is what keeps the branches as the reader set them. `app.config.ts` does not bind it,
  because that would add the service to the initial bundle.

### Rail and flyout

- From `--layout-breakpoint-xl` (80 rem, 1280 px) the rail shows at the left, stays in view under
  the header and scrolls inside itself, and the Menu button is hidden. Below that width the rail is
  hidden and the Menu button shows. Style rules decide this; the XL viewport of the requirements'
  definitions is a different width.
- **`TopicMenuDialog`** (new, Member web app) — opened from "Open menu" with CDK Dialog, which is
  imported when first pressed. CDK Dialog supplies the modal behaviour, the focus trap, Escape and
  focus return (ADR 0017). The component draws the scrim and a panel from the left, named "All
  topics", with the lockup, "Close menu" and `cf-topic-menu`. Focus starts on "Close menu" and
  returns to "Open menu". The scrim, Escape and "Close menu" close it. A chosen link closes the
  dialog by its ref and then navigates (`AGENTS.md`). The page that opened it closes it when
  destroyed, and it closes when the window widens to 1280 px. The panel is the design system's
  `drawer` from the left (`drawer--start`): `cf-drawer` with `side="start"`, `flush` and the
  lockup in its head.

### Routes

`topics/:slug` is routed twice in `member-app.routes.ts`, as `stories/:slug` is: for a visitor
(`signedOutGuard`), and as a child of the member shell. Both load the same `TopicPage`.

### Touch, keyboard and narrow windows

Every link and button is a native element with a target of at least 44 × 44 px. The popular topics
scroll inside their own row, and the page does not scroll sideways at 320 px (`L2-088` AC8). From
768 px to 991 px the member header above the topic row is designed to keep all its destinations
in view; the built header does not yet (`member-home/navigate-member-app`).

### A window that widens with the flyout open

The requirement does not say what happens. The flyout closes, because from 1280 px the rail shows
the same menu and the Menu button that opened it is gone.

## Requirements

The feature realizes the following level-2 (L2) requirements. The specification states its
requirements as acceptance criteria; the text below condenses those criteria faithfully.

| L2 ID    | Refines (L1) | Requirement |
| -------- | ------------ | ----------- |
| `L2-088` | `L1-024`     | For a visitor on the front page, a topic page or a story, the masthead shall hold the lockup, "Sign in", "Join free" and, under them, a navigation named "Popular topics" that scrolls inside itself, with the search button at its far right outside the scrolling row; the topic of a topic page shall be current. At 1280 px or wider the topic menu shall be a left column with no Menu button; narrower, "Open menu" shall open it as a flyout from the left over a scrim: a modal dialog named "All topics" with the lockup and "Close menu", focus starting on "Close menu", kept inside and returned to "Open menu", closed by "Close menu", Escape or the scrim. The menu shall hold, for a visitor, "Latest stories"; under "Topics" the main topics with their sub-topics; "The Abundant Weekly" and "Subscribe & RSS". A main topic with sub-topics shall have a name linking to its page and a button "<topic> sub-topics" with `aria-expanded` that leaves page and focus in place; Pros shall have none. On a topic page or story the branch of the page's topic (a story's main topic) shall start open and others stay as the reader set them; the topic page's link, or "Latest stories" on the front page, shall be current. A signed-in member on a story or topic page shall have the popular topics, search, the menu and, below 1280 px, "Open menu", under the member navigation, without "Sign in", "Join free" or "Latest stories". Every link and button shall work by touch and keyboard with targets of at least 44 × 44 px, the current page shall not be marked by colour alone, and nothing shall scroll the page sideways at 320 px. |
| `L2-008` | `L1-004`     | A signed-in member on a story or a topic page shall keep the member header, bottom bar and footer, with the topic navigation and site search added; no other member screen shall have them (AC6). |

## Diagrams

### System context

Visitors and members move through the news by topic.

![C4 system context for navigating topics](diagrams/c4-context.png)

### Containers

The navigation lives in the Member web app. The catalogue ships with it, so the menu asks the API
for nothing.

![C4 container view for navigating topics](diagrams/c4-container.png)

### Components

Each page wraps itself in `TopicFrame`, which draws the row and the rail and opens the flyout.

![C4 component view for navigating topics](diagrams/c4-component.png)

### Class structure

The rail and the flyout draw one `TopicMenu` from one `TopicMenuState`.

![Class diagram for navigating topics](diagrams/class.png)

### Behaviour — open and close the flyout

The dialog code loads on the first press, and focus returns to the button that opened it.

![Sequence diagram for opening the topic menu](diagrams/sequence-open-menu.png)

### Behaviour — follow a topic

A chosen topic closes the flyout, opens the topic's page and opens its branch in the menu.

![Sequence diagram for following a topic](diagrams/sequence-follow-topic.png)
