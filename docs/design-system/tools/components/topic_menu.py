from dslib import cf_ui, ex, icon, kbd, matrix, mock, themes

CUR = ' aria-current="page"'


def menu(current="latest", uid="tm", member=False):
    """The product menu, linking nowhere, framed at the rail's width."""
    html = cf_ui.topic_menu(current, uid=uid, member=member)
    import re
    html = re.sub(r'href="[^"]*"', 'href="#top"', html).replace(" data-mock-toggle", "")
    return html.replace('aria-label="All topics"', f'aria-label="All topics, example {uid}"')


def framed(current="latest", uid="tm", member=False):
    return f'<div style="width: var(--layout-sidebar-width); max-width: 100%;">{menu(current, uid, member)}</div>'


CHEVRON = icon("chevron-down")

SPEC = {
    "lead": "The topic menu is the public site's left accordion: it reaches every topic page, including those the popular-topics row leaves out.",
    "meta": ["Status: new", "<code>&lt;nav&gt;</code> + disclosure buttons", "Public site"],
    "overview": """<p>Seven hubs, each with its sub-topics, between \"Latest stories\" and the newsletter links. It appears in two places with the same markup:</p>
<ul>
<li><b>Rail</b> (<code>.site__rail</code>, see <a href="masthead.html">Masthead</a>): a fixed left column from 1280px.</li>
<li><b>Flyout</b>: below 1280px, inside a left <a href="drawer.html">drawer</a> (<code>.drawer--start</code>) opened by the masthead's Menu button.</li>
</ul>
<p>A hub's name is a link to its page; the button beside it only shows or hides its sub-topics. They are two targets because they are two actions. A hub with no sub-topics (Pros) has no button.</p>
<p>A signed-in member's menu, shown as the rail or opened from the member <a href="masthead.html">topic row</a>, leaves out Latest stories: for them <code>/</code> is Home (L2-088).</p>""",
    "anatomy": {
        "figure": framed("strength", "an"),
        "callouts": [(50, 7), (20, 17), (92, 27), (30, 40), (40, 94)],
        "parts": [
            ("Latest stories", "<code>.topic-menu__link</code> to the front page."),
            ("Heading", "<code>.topic-menu__heading</code>, \"Topics\", names the list."),
            ("Toggle", "<code>.topic-menu__toggle</code>: a chevron button with <code>aria-expanded</code>, named \"Training sub-topics\"."),
            ("Sub-topics", "<code>.topic-menu__sub</code> of <code>.topic-menu__sublink</code>, behind a hairline; the current one has an accent bar."),
            ("More", "<code>.topic-menu__more</code>: The Abundant Weekly and Subscribe &amp; RSS, quiet links."),
        ],
    },
    "variants": "<h3>Front page</h3>" + ex(framed("latest", "v1"), "Latest stories is current; every hub is closed.", True)
    + "<h3>On a sub-topic</h3>" + ex(framed("strength", "v2"), "Strength: Training starts open and Strength is current.", True)
    + "<h3>On a hub</h3>" + ex(framed("community", "v3"), "Community: the hub is current and open.", True)
    + "<h3>Signed-in member</h3>" + ex(framed("strength", "v4", member=True), "No Latest stories.", True),
    "sizes": "<p>One size. <code>--layout-sidebar-width</code> (256px) as a rail; <code>--layout-nav-drawer-width</code> (300px, at most 85% of the screen) in the flyout. Every link and toggle is at least 44px tall; sub-topic links in the rail tighten to <code>--control-height-sm</code> with a fine pointer.</p>",
    "states": {
        "intro": "<p>A link is current through <code>aria-current=\"page\"</code>; a hub is open through the toggle's <code>aria-expanded</code>, which also turns the chevron. The closed list is <code>hidden</code>. Arriving on a topic opens its hub and leaves the others as the reader set them.</p>",
        "matrix": matrix([("Default", ""), ("Hover", ' data-state="hover"'), ("Focus", ' data-state="focus"'), ("Current", CUR)], [
            ("Hub link", '<a class="topic-menu__link" href="#top"{a}>Training</a>'),
            ("Sub-topic link", '<a class="topic-menu__sublink" href="#top"{a}>Strength</a>'),
            ("Quiet link", '<a class="topic-menu__link topic-menu__link--quiet" href="#top"{a}>The Abundant Weekly</a>', {"Current": None}),
            ("Toggle", f'<button class="topic-menu__toggle" type="button" aria-expanded="false" aria-label="Training sub-topics"{{a}}>{CHEVRON}</button>', {"Current": None}),
        ]),
        "themes": themes(framed("strength", "th")),
        "notes": "<ul><li><b>Current</b> is weight and a tint (hubs) or an accent bar (sub-topics), never colour alone.</li><li>The menu is static content: it has no loading, empty or error state, and it stays while the page under it loads or fails.</li></ul>",
    },
    "responsive": "<ul><li><b>Below 1280px</b> (<code>--layout-breakpoint-xl</code>): no rail; the menu flies out from the left in a drawer over a scrim, and the masthead shows the Menu button.</li><li><b>From 1280px</b>: a sticky column under the masthead that scrolls inside itself; the Menu button is hidden.</li></ul>",
    "theming": "<p>Reads <code>--color-fg-default</code> and <code>--color-fg-muted</code>, <code>--color-bg-subtle</code> on hover, <code>--color-accent-subtle</code> and <code>--color-fg-accent</code> for current, and <code>--color-border-default</code> for rules.</p>",
    "accessibility": {
        "pattern": "<p>A <code>&lt;nav aria-label=\"All topics\"&gt;</code> of links, each hub with a <a href=\"https://www.w3.org/WAI/ARIA/apg/patterns/disclosure/examples/disclosure-navigation/\">disclosure button</a>. It is not a <code>menu</code> or a <code>tree</code>. In the flyout the drawer is a modal dialog: focus starts on Close, stays inside, and returns to Open menu.</p>",
        "keys": [
            (kbd("Tab") + " / " + kbd("Shift", "Tab"), "Every link and toggle, in reading order; closed sub-topics are skipped."),
            (kbd("Enter") + " / " + kbd("Space"), "On a toggle, shows or hides the sub-topics; focus stays on the toggle."),
            (kbd("Esc"), "In the flyout, closes the drawer."),
        ],
        "focus": "<p>The shared 2px <code>--color-focus-ring</code>. Expanding never moves focus.</p>",
        "labelling": "<p>Each toggle's name stays \"&lt;Hub&gt; sub-topics\" in both states; <code>aria-expanded</code> carries the state. The prototype swaps \"Expand\" and \"Collapse\" in the name, which announces the state twice.</p>",
        "pairs": [
            ("Link", "--color-fg-default", "--color-bg-surface", 4.5),
            ("Sub-topic and quiet link", "--color-fg-muted", "--color-bg-surface", 4.5),
            ("Current link", "--color-fg-accent", "--color-accent-subtle", 4.5),
            ("Current sub-topic", "--color-fg-accent", "--color-bg-surface", 4.5),
            ("Focus ring", "--color-focus-ring", "--color-bg-surface", 3),
        ],
        "motion": "<p>The chevron turns over <code>--duration-base</code>; reduced motion stops it. The flyout's slide is the drawer's.</p>",
        "touch": "<p>Links and toggles are at least 44px.</p>",
    },
    "content": "<ul><li>Hubs, in order: Training, Nutrition, Faith &amp; Body, Life Stages, Community, Pros, Tech &amp; Gear.</li><li>\"Latest stories\" names the front page.</li></ul>",
    "dodont": [
        ("do", framed("strength", "do"), "A link to the hub and a separate toggle."),
        ("dont", '<div style="width: var(--layout-sidebar-width);"><nav class="topic-menu" aria-label="All topics, don\'t example"><button class="topic-menu__link" type="button">Training ▾</button></nav></div>',
         "One control that both navigates and expands: nobody can tell which it will do."),
        ("do", framed("latest", "do2"), "One <code>aria-current</code>: where the reader is."),
        ("dont", '<div style="width: var(--layout-sidebar-width);"><nav class="topic-menu" aria-label="All topics, second don\'t example"><a class="topic-menu__link" href="#top" aria-current="page">Training</a><a class="topic-menu__link" href="#top" aria-current="page">Strength</a></nav></div>',
         "Marking the hub and the sub-topic both current."),
    ],
    "tokens": [
        ("Rail / flyout width", "--layout-sidebar-width / --layout-nav-drawer-width", "value"),
        ("Link target", "--target-comfortable", "value"),
        ("Link radius", "--radius-md", "value"),
        ("Link type", "--font-size-ui / --font-weight-semibold", "value"),
        ("Current surface / text", "--color-accent-subtle / --color-fg-accent", "color"),
        ("Rules", "--color-border-default", "color"),
        ("Chevron", "--duration-base / --ease-standard", "value"),
    ],
    "code": {
        "snippet": '''<nav class="topic-menu" aria-label="All topics">
  <a class="topic-menu__link" href="/">Latest stories</a>
  <p class="topic-menu__heading" id="topics-heading">Topics</p>
  <ul class="topic-menu__list" aria-labelledby="topics-heading">
    <li>
      <div class="topic-menu__row">
        <a class="topic-menu__link" href="/topics/training">Training</a>
        <button class="topic-menu__toggle" type="button" aria-expanded="true"
                aria-controls="training-topics" aria-label="Training sub-topics">…</button>
      </div>
      <ul class="topic-menu__sub" id="training-topics">
        <li><a class="topic-menu__sublink" href="/topics/strength" aria-current="page">Strength</a></li>
      </ul>
    </li>
  </ul>
</nav>''',
        "classes": [
            ("<code>.topic-menu</code>", "The navigation block."),
            ("<code>__link</code> <code>__link--quiet</code>", "Latest stories and hubs; quiet for the newsletter links."),
            ("<code>__heading</code> <code>__list</code> <code>__row</code> <code>__toggle</code>", "The accordion."),
            ("<code>__sub</code> <code>__sublink</code> <code>__more</code>", "Sub-topics and the foot links."),
            ("<code>aria-expanded</code> <code>aria-current=\"page\"</code>", "Open and current states."),
        ],
    },
    "sources": {
        "mocks": [
            mock("pages/landing/default", "rail from 1280px, Latest stories current"),
            mock("pages/topic-landing/subtopic", "Training open, Strength current"),
            mock("dialogs/topic-menu/default", "flyout from the front page"),
            mock("dialogs/topic-menu/topic-open", "flyout from a topic page"),
            mock("dialogs/topic-menu/member", "a member's flyout"),
        ],
        "drift": "From the frame (<code>shared/cf/SiteShell.tsx</code>): hubs and sub-topics are links, not buttons, since each opens a page; every target is at least 44px where the frame's toggles are 36px; the toggle's name no longer changes with its state.",
    },
}
