from cf_data import ST
from dslib import ex, icon, image, kbd, matrix, mock, na, themes

CUR = ' aria-current="page"'


def head(uid, title="Strength", tagline="Lifting without the shame: the basics, done well.", parent=True, tabs=True, tab=None):
    up = f'<a class="topic-head__parent" href="#top">Training {icon("chevron-right")}</a>' if parent else ""
    links = "".join(f'<a class="section-nav__link" href="#top"{CUR if t == (tab or title) else ""}>{t}</a>'
                    for t in ["All Training", "Running", "Strength", "Workouts", "Recovery"])
    nav = f'<nav class="section-nav topic-head__tabs" aria-label="Training topics, example {uid}">{links}</nav>' if tabs else ""
    plain = "" if tabs else " topic-head--plain"
    return (f'<div class="topic-head{plain}" style="width: 100%;"><div class="topic-head__inner">{up}'
            f'<p class="display topic-head__title">{title}</p><p class="topic-head__tagline">{tagline}</p>{nav}</div></div>')


def row(uid):
    cards = "".join(
        f'<li><a class="story-card" href="#top">{image(ST[i]["image"], "story-card__image")}'
        f'<span class="story__section story-card__section">{t}</span><span class="story-card__title">{ST[i]["title"]}</span></a></li>'
        for i, t in [("easter-5k-record", "Events"), ("okafor-interview", "Pros"), ("sabbath-rest", "Sabbath &amp; Rest")])
    return (f'<section class="topic-row" style="width: 100%;" aria-label="Training, example {uid}"><div class="topic-row__head">'
            '<p class="display topic-row__title"><a href="#top">Training</a></p>'
            f'<a class="topic-row__all" href="#top">See all<span class="visually-hidden"> Training</span> {icon("arrow-right")}</a></div>'
            f'<ul class="topic-row__list">{cards}</ul></section>')


def explore_link(name, tagline, a=""):
    return (f'<a class="topic-explore__link" href="#top"{a}><span class="topic-explore__body"><span class="topic-explore__name">{name}</span>'
            f'<span class="topic-explore__tagline">{tagline}</span></span>{icon("arrow-right", "icon--md topic-explore__arrow")}</a>')


EXPLORE = ('<ul class="topic-explore" style="width: 100%;">'
           f'<li>{explore_link("Nutrition", "Eating to train, cooking for a crowd, and fasting without falling over.")}</li>'
           f'<li>{explore_link("Faith &amp; Body", "Where scripture, rest and the body we were given meet.")}</li></ul>')

SPEC = {
    "lead": "The topic head names a topic page; with it come the two other ways into a topic: a front-page row and the Keep exploring list.",
    "meta": ["Status: new", "<code>h1</code> + <code>&lt;nav&gt;</code>", "Public site"],
    "overview": """<ul>
<li><b>Topic head</b> (<code>.topic-head</code>): on a sub-topic, a link up to its hub; the <code>h1</code>; one sentence; and the hub's tabs, which are a <a href="masthead.html">section nav</a>.</li>
<li><b>Topic row</b> (<code>.topic-row</code>): on the front page, a ruled topic name, See all, and three <a href="story.html">story cards</a>. Also used without its rule (<code>--plain</code>) to head \"From Training\" on a thin sub-topic.</li>
<li><b>Keep exploring</b> (<code>.topic-explore</code>): the other hubs, when a topic has little or nothing to read.</li>
</ul>""",
    "anatomy": {
        "figure": head("an"),
        "callouts": [(28, 30), (55, 44), (78, 62), (82, 79)],
        "parts": [
            ("Parent", "<code>.topic-head__parent</code>: the hub, on sub-topics only."),
            ("Title", "<code>.topic-head__title</code>, the page's <code>h1</code>."),
            ("Tagline", "<code>.topic-head__tagline</code>, one sentence."),
            ("Tabs", "<code>.topic-head__tabs</code>: \"All &lt;hub&gt;\" and each sub-topic."),
        ],
    },
    "variants": "<h3>Sub-topic</h3>" + ex(head("v1"), "With its parent link.", True, mod="block")
    + "<h3>Hub</h3>" + ex(head("v2", "Training", "Plans, form and honest advice for moving well.", parent=False, tab="All Training"), "No parent link.", True, mod="block")
    + "<h3>No sub-topics</h3>" + ex(head("v3", "Pros", "Meet the coaches, trainers and therapists in the directory.", parent=False, tabs=False), "<code>.topic-head--plain</code>.", True, mod="block")
    + "<h3>Front-page topic row</h3>" + ex(row("v4"), "Three cards under a ruled name.", True, mod="block")
    + "<h3>Keep exploring</h3>" + ex(EXPLORE, "The other hubs.", True, mod="block"),
    "sizes": na("One size each; only the title's type steps up from 640px."),
    "states": {
        "intro": "<p>The blocks have no states of their own; their links do. While a topic's stories load or after they fail, the head stays.</p>",
        "matrix": matrix([("Default", ""), ("Hover", ' data-state="hover"'), ("Focus", ' data-state="focus"')], [
            ("Parent", f'<a class="topic-head__parent" href="#top"{{a}}>Training {icon("chevron-right")}</a>'),
            ("See all", f'<a class="topic-row__all" href="#top"{{a}}>See all {icon("arrow-right")}</a>'),
            ("Explore link", explore_link("Nutrition", "Eating to train.", "{a}")),
        ]),
        "themes": themes(head("th"), "block"),
        "notes": "<ul><li>An empty topic says \"Nothing in &lt;topic&gt; yet\" and shows Keep exploring.</li></ul>",
    },
    "responsive": "<ul><li><b>Phones</b>: the tabs scroll sideways; the row's cards stack.</li><li><b>From 640px</b>: padding 24px; the title steps up.</li><li><b>From 768px</b>: three cards across.</li></ul>",
    "theming": "<p>Semantic foreground, accent and border tokens; dark theme swaps them.</p>",
    "accessibility": {
        "pattern": "<p>One <code>h1</code> per topic page. The tabs are links in a <code>nav</code> labelled \"&lt;Hub&gt; topics\" with <code>aria-current</code>, not a tab list.</p>",
        "keys": [(kbd("Tab"), "Parent, tabs, then the page."), (kbd("Enter"), "Follows the link.")],
        "focus": "<p>The shared focus ring.</p>",
        "labelling": "<p>\"See all\" carries the topic's name as hidden text, so three rows do not give three identical links.</p>",
        "pairs": [
            ("Title", "--color-fg-default", "--color-bg-surface", 4.5),
            ("Tagline", "--color-fg-muted", "--color-bg-surface", 4.5),
            ("Parent and See all", "--color-fg-accent", "--color-bg-surface", 4.5),
        ],
        "motion": na("Nothing moves.")["na"],
        "touch": "<p>Tabs and See all are at least 44px on touch.</p>",
    },
    "content": "<ul><li>Taglines are one sentence.</li><li>The first tab is \"All &lt;hub&gt;\".</li></ul>",
    "dodont": [
        ("do", head("do1"), "The topic is the <code>h1</code>; the hub is a link above it."),
        ("dont", head("dont1", tagline="Strength stories, news, guides, plans, tips, interviews and much more for everyone of every level."), "A tagline that lists everything."),
        ("do", EXPLORE, "Offer somewhere to go when a topic is thin."),
        ("dont", '<p class="river__empty">Nothing here.</p>', "A dead end that does not name the topic."),
    ],
    "tokens": [
        ("Title type", "--font-size-5xl / --font-size-6xl", "value"),
        ("Tagline", "--color-fg-muted", "color"),
        ("Parent / See all", "--color-fg-accent", "color"),
        ("Row rule", "--border-width-rule", "value"),
        ("Container", "--layout-container-max", "value"),
    ],
    "code": {
        "snippet": '''<div class="topic-head">
  <div class="topic-head__inner">
    <a class="topic-head__parent" href="/topics/training">Training …</a>
    <h1 class="display topic-head__title">Strength</h1>
    <p class="topic-head__tagline">Lifting without the shame: the basics, done well.</p>
    <nav class="section-nav topic-head__tabs" aria-label="Training topics">…</nav>
  </div>
</div>''',
        "classes": [
            ("<code>.topic-head</code> <code>--plain</code> <code>__inner</code> <code>__parent</code> <code>__title</code> <code>__tagline</code> <code>__tabs</code>", "The page head."),
            ("<code>.topic-rows</code> <code>.topic-row</code> <code>__head</code> <code>__head--plain</code> <code>__title</code> <code>__all</code> <code>__list</code>", "Topic rows."),
            ("<code>.topic-explore</code> <code>__link</code> <code>__body</code> <code>__name</code> <code>__tagline</code> <code>__arrow</code>", "Keep exploring."),
        ],
    },
    "sources": {
        "mocks": [
            mock("pages/topic-landing/default", "hub head and tabs"),
            mock("pages/topic-landing/subtopic", "parent link, From Training"),
            mock("pages/topic-landing/few-stories", "plain head, Keep exploring"),
            mock("pages/topic-landing/empty", "empty topic"),
            mock("pages/topic-landing/member", "a member's topic page"),
            mock("pages/landing/default", "front-page topic rows"),
        ],
        "drift": "Rebuilt from the Topic Landing and Landing frames as BEM and tokens.",
    },
}
