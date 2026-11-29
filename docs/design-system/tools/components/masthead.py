import re

from cf_data import HEADER_TOPICS, TOPIC_LABEL
from dslib import cf_ui, ex, icon, kbd, matrix, mock, themes

CUR = ' aria-current="page"'
LOCKUP = cf_ui.lockup("#top")
def member_row(current="strength", label="Popular topics, member example"):
    """A member's topic row, linking nowhere."""
    html = cf_ui.member_topic_row(current)
    html = re.sub(r'href="[^"]*"', 'href="#top"', html)
    html = re.sub(r' data-mock-href="[^"]*"', "", html)
    return html.replace('aria-label="Popular topics"', f'aria-label="{label}"')


ACTIONS = ('<div class="site-header__actions">'
           '<a class="btn btn--ghost site-header__signin" href="#top">Sign in</a>'
           '<a class="btn btn--primary" href="#top">Join free</a></div>')


def topics(current="latest", label="Popular topics", search_open=False):
    """The product's topics masthead, linking nowhere."""
    html = cf_ui.public_masthead(current, search="<span></span>" if search_open else "")
    html = re.sub(r'href="[^"]*"', 'href="#top"', html)
    html = re.sub(r' (data-mock-href="[^"]*"|aria-controls="[^"]*")', "", html)
    return html.replace('<span></span>', '').replace('aria-label="Popular topics"', f'aria-label="{label}"')


STORY = f'<header class="masthead"><div class="masthead__bar">{LOCKUP}{ACTIONS}</div></header>'
PLAIN = (f'<header class="masthead masthead--plain"><div class="masthead__bar">{LOCKUP.replace("lockup\"", "lockup lockup--fit\"", 1)}'
         f'<a class="btn btn--ghost masthead__back" href="#top">{icon("arrow-left")}Back to news</a></div></header>')
LEGAL = (f'<header class="masthead"><div class="masthead__bar">{LOCKUP}'
         '<a class="btn btn--ghost masthead__back masthead__back--ink" href="#top">Terms of Service</a></div></header>')

SPEC = {
    "lead": "The masthead heads every public page: the nameplate, the way in (Sign in, Join free) and, on the editorial pages, the popular topics and search.",
    "meta": ["Status: updated", "<code>&lt;header&gt;</code> + <code>&lt;nav&gt;</code>", "Public site"],
    "overview": """<p>It is the header of every public page that is not a sign-in form. Members inside the app see the <a href="top-bar.html">app header</a> instead, with the member topic row under it on stories and topic pages; the newsletter's web version has its own brand band (<a href="issue.html">Newsletter issue</a>).</p>
<ul>
<li><b>Topics</b> (<code>.masthead--topics</code>): the front page, topic pages and stories. A full-width bar with the Menu button (below 1280px), the lockup, Sign in and Join free; under it a row of the eight most-read topics with search at its far right. Sticky. Under it, <code>.site__body</code> holds the <a href="topic-menu.html">topic menu</a> rail and the page.</li>
<li><b>Member</b> (<code>.masthead--member</code>): on a signed-in member's story or topic page, under the <a href="top-bar.html">app header</a>. The topic row alone, with the Menu button at its left, then the popular topics and search. No Sign in or Join free. It sticks under the app header; <code>.site__body--app</code> holds the rail and the page.</li>
<li><b>Bar only</b> (<code>.masthead</code>): the public profile and the console's story preview.</li>
<li><b>Plain</b> (<code>.masthead--plain</code>): Subscribe. Not sticky, and the actions give way to one quiet "Back to news" (<code>.masthead__back</code>).</li>
<li><b>Legal</b> (<code>.masthead__back--ink</code>): Privacy and Terms. Sticky, with a link to the other legal page in ink.</li>
</ul>""",
    "anatomy": {
        # The Menu button is forced on: the figure keeps all five parts at any window width.
        "figure": '<div style="width: 100%; min-width: 0;">' + topics("strength", "Popular topics, anatomy").replace(
            'class="icon-button masthead__menu"', 'class="icon-button masthead__menu" style="display: inline-flex;"') + "</div>",
        "callouts": [(11, 14), (68, 14), (83, 14), (14, 86), (90, 86)],
        "parts": [
            ("Menu", "<code>.masthead__menu</code>: opens the topic menu flyout; hidden from 1280px, where the rail shows."),
            ("Sign in", "Ghost button, <code>.site-header__signin</code>; hidden below 640px."),
            ("Join free", "The one primary action on public pages."),
            ("Popular topics", "A <code>.section-nav.masthead__popular</code> of eight links that scrolls sideways."),
            ("Search", "<code>.masthead__search</code>: outside the scrolling row, so it never leaves the screen. Opens the <a href=\"search-panel.html\">search panel</a>."),
        ],
    },
    "variants": "<h3>Front page</h3>" + ex(topics(label="Popular topics, front page example"), "No topic is current.", True, mod="block")
    + "<h3>On a topic</h3>" + ex(topics("strength", "Popular topics, topic example"), "A topic in the row is current.", True, mod="block")
    + "<h3>Search open</h3>" + ex(topics(label="Popular topics, search example", search_open=True), "The button is Close search.", True, mod="block")
    + "<h3>Member topic row</h3>" + ex(member_row(), "Under the app header on a story or topic page. From 1280px the Menu button hides.", True, mod="block")
    + "<h3>Bar only</h3>" + ex(STORY, "The public profile and the story preview.", True, mod="block")
    + "<h3>Plain</h3>" + ex(PLAIN, "Subscribe: <code>.masthead--plain</code> is static, with a muted Back to news.", True, mod="block")
    + "<h3>Legal</h3>" + ex(LEGAL, "Privacy: the other legal page in ink (<code>.masthead__back--ink</code>).", True, mod="block"),
    "sizes": "<p>One size. The bar is <code>--layout-topbar-height</code> (64px); the topic row adds <code>--target-comfortable</code> (44px).</p>",
    "states": {
        "intro": "<p>The bar has no states; its links and buttons do. A topic is current through <code>aria-current=\"page\"</code>; search is open through the button's <code>aria-expanded</code>. Buttons follow <a href=\"button.html\">Button</a>.</p>",
        "matrix": matrix([("Default", ""), ("Hover", ' data-state="hover"'), ("Focus", ' data-state="focus"'), ("Current", CUR)], [
            ("Topic link", '<a class="section-nav__link" href="#top"{a}>Strength</a>'),
            ("Search", f'<button class="masthead__search" type="button" aria-label="Search" aria-expanded="false"{{a}}>{icon("search", "icon--md")}</button>', {"Current": None}),
            ("Back to news", f'<a class="btn btn--ghost masthead__back" href="#top"{{a}}>{icon("arrow-left")}Back to news</a>', {"Current": None}),
            ("Legal back (ink)", '<a class="btn btn--ghost masthead__back masthead__back--ink" href="#top"{a}>Terms of Service</a>', {"Current": None}),
        ]),
        "themes": themes(topics("strength", "Popular topics, theme example"), "block"),
        "notes": """<ul>
<li><b>Current</b> is colour plus a 2px underline; <b>search open</b> is a tint, the accent colour and a close icon.</li>
<li>The masthead is static: loading, empty and error states only change what is under it.</li>
</ul>""",
    },
    "responsive": """<ul>
<li><b>Below 360px</b>: the wordmark is visually hidden (<code>.lockup--fit</code>) on the topics and plain mastheads, so the bar fits at 320px.</li>
<li><b>Below 640px</b>: "Sign in" hides; search is 48px wide.</li>
<li><b>From 640px</b> (<code>--layout-breakpoint-sm</code>): Sign in shows; search is 56px wide.</li>
<li><b>Below 1280px</b>: the Menu button shows and the topic menu is a flyout.</li>
<li><b>From 1280px</b> (<code>--layout-breakpoint-xl</code>): no Menu button; the rail sits under the masthead.</li>
<li>The topics bar runs the full width; the bar-only and plain forms stop at <code>--layout-container-max</code>.</li>
</ul>""",
    "theming": "<p>The masthead reads <code>--color-bg-surface</code> over a hairline <code>--color-border-default</code>. Topic links read <code>--color-fg-muted</code>, hover <code>--color-fg-default</code>, current <code>--color-fg-accent</code>; open search reads <code>--color-accent-subtle</code>. Dark theme swaps every one through the semantic tokens.</p>",
    "accessibility": {
        "pattern": "<p>A <code>&lt;header&gt;</code> outside <code>&lt;main&gt;</code>, the page's banner landmark, holding a <code>&lt;nav aria-label=\"Popular topics\"&gt;</code> of plain links, distinct from the topic menu's \"All topics\". A <a href=\"skip-link.html\">skip link</a> comes first and passes the header and the rail.</p>",
        "keys": [
            (kbd("Tab") + " / " + kbd("Shift", "Tab"), "Menu, lockup, Sign in, Join free, each topic, then Search."),
            (kbd("Enter") + " / " + kbd("Space"), "Menu opens the flyout; Search opens or closes the panel."),
        ],
        "focus": "<p>The shared 2px <code>--color-focus-ring</code>; inset in the topic row, whose scrolling would clip it. The sticky masthead must not cover focus: pages under it set <code>scroll-padding-top</code>.</p>",
        "labelling": "<p>Menu is \"Open menu\" with <code>aria-haspopup=\"dialog\"</code>; the search button is \"Search\", then \"Close search\".</p>",
        "pairs": [
            ("Topic link", "--color-fg-muted", "--color-bg-surface", 4.5),
            ("Current topic", "--color-fg-accent", "--color-bg-surface", 4.5),
            ("Open search icon", "--color-fg-accent", "--color-accent-subtle", 3),
            ("Hovered topic", "--color-fg-default", "--color-bg-surface", 4.5),
            ("Focus ring", "--color-focus-ring", "--color-bg-surface", 3),
        ],
        "motion": "<p>Link colour and underline change over <code>--duration-fast</code>; reduced motion zeroes it. The masthead never hides or shrinks on scroll.</p>",
        "touch": "<p>Menu, topic links and Search are at least 44px. On a phone the topic row scrolls by swipe; the last link is visibly cut at the edge.</p>",
    },
    "content": """<ul>
<li>Popular topics, in this order: Running, Strength, Workouts, Meal Prep, Fasting, Mental Health, Church Sports, Events.</li>
<li>Actions: \"Sign in\" and \"Join free\", never \"Log in\" or \"Register\".</li>
<li>The plain variant's link says where it goes: \"Back to news\". The legal variant names the other page.</li>
</ul>""",
    "dodont": [
        ("do", topics("strength", "Popular topics, do example"), "Topics are links with one <code>aria-current</code>; search stays put beside the scrolling row."),
        ("dont", '<header class="masthead"><nav class="section-nav" aria-label="Popular topics, don\'t example">'
         + "".join(f'<a class="section-nav__link" href="#top">{TOPIC_LABEL[t]}</a>' for t in HEADER_TOPICS)
         + f'<button class="masthead__search" type="button" aria-label="Search">{icon("search", "icon--md")}</button></nav></header>',
         "Search inside the scrolling row: on a phone it scrolls out of sight."),
        ("do", PLAIN, "Subscribe: one quiet way back; the form is the only call to action."),
        ("dont", topics(label="Popular topics, second don't example"), "The topics masthead on Subscribe: the topics invite a detour from the one job."),
    ],
    "tokens": [
        ("Surface / border", "--color-bg-surface / --color-border-default", "color"),
        ("Topic link / hover", "--color-fg-muted / --color-fg-default", "color"),
        ("Current topic / underline", "--color-fg-accent", "color"),
        ("Open search", "--color-accent-subtle", "color"),
        ("Bar height", "--layout-topbar-height", "value"),
        ("Topic row height", "--target-comfortable", "value"),
        ("Search width", "--space-12 / --space-14", "value"),
        ("Rail width", "--layout-sidebar-width", "value"),
        ("Link type", "--font-size-ui / --font-weight-semibold", "value"),
        ("Underline", "--border-width-thick", "value"),
        ("Stacking", "--z-sticky", "value"),
    ],
    "code": {
        "snippet": '''<header class="masthead masthead--topics">
  <div class="masthead__bar">
    <button class="icon-button masthead__menu" type="button" aria-label="Open menu" aria-haspopup="dialog" aria-expanded="false">…</button>
    <a class="lockup lockup--fit" href="/">…<span class="lockup__name">Christian Fitness</span></a>
    <div class="site-header__actions">…</div>
  </div>
  <div class="masthead__topics">
    <nav class="section-nav masthead__popular" aria-label="Popular topics">
      <a class="section-nav__link" href="/topics/running">Running</a>
      …
    </nav>
    <button class="masthead__search" type="button" aria-label="Search" aria-expanded="false">…</button>
  </div>
</header>
<div class="site__body">
  <div class="site__rail"><nav class="topic-menu" aria-label="All topics">…</nav></div>
  <div class="site__content"><main id="main">…</main></div>
</div>''',
        "classes": [
            ("<code>.masthead</code>", "Sticky public header: surface, hairline under it."),
            ("<code>.masthead--topics</code> <code>__menu</code> <code>__topics</code> <code>__popular</code> <code>__search</code>", "The editorial header."),
            ("<code>.masthead--member</code>", "The topic row alone, sticky under the app header."),
            ("<code>.site__body--app</code>", "The rail and page inside the member shell; the footer stays at the foot."),
            ("<code>.masthead--plain</code>", "Static: scrolls away (Subscribe)."),
            ("<code>.masthead__bar</code>", "The 64px row."),
            ("<code>.masthead__back</code> <code>--ink</code>", "Ghost button pushed right; muted, or ink for the legal pair."),
            ("<code>.site__body</code> <code>.site__rail</code> <code>.site__content</code>", "The page beside the topic menu."),
            ("<code>.section-nav</code> <code>.section-nav__link</code>", "Sideways-scrolling links; also a topic page's tabs."),
        ],
    },
    "sources": {
        "mocks": [
            mock("pages/landing/default", "topics masthead on the front page"),
            mock("pages/topic-landing/subtopic", "a current topic"),
            mock("pages/landing/search", "search open"),
            mock("pages/story/default", "topics masthead on a story"),
            mock("pages/story/member", "member topic row on a story"),
            mock("pages/topic-landing/member", "member topic row and rail"),
            mock("pages/profile/public", "bar only"),
            mock("pages/subscribe/default", "plain masthead with Back to news"),
            mock("pages/privacy/default", "legal masthead, ink link to Terms"),
            mock("pages/terms/default", "ink link to Privacy"),
            mock("pages/newsletter/default", "no site masthead: the issue's own brand band, see Newsletter issue"),
        ],
        "drift": "The front page's section tabs (Latest, Events, Training…) were replaced by the popular-topics row and the topic menu (Magic Patterns <code>shared/cf/SiteShell.tsx</code>). The built masthead component still has the section tabs. The frame's topic links are buttons; here they are links.",
    },
}
