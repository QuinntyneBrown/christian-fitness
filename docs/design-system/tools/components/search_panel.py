from dslib import ex, icon, kbd, matrix, mock, themes

# .search-panel hangs under the masthead; here it sits in the flow.
FRAME = '<div style="position: relative; width: 100%; height: {h};"><div class="search-panel" style="top: 0;"{label}>{inner}</div></div>'


def result(topic, title, a=""):
    return (f'<a class="search-panel__result" href="#top"{a}><span class="search-panel__kicker">{topic}</span>'
            f'<span class="search-panel__title">{title}</span></a>')


LATEST = [("Church Sports", "A West End church turned its basement into a free gym"),
          ("Events", "Easter Sunrise 5K hits a record 142 sign-ups with ten days to go"),
          ("Pros", "Danielle Okafor on coaching strength without the shame")]
HITS = [("Running", "Twelve GTA churches will run the Toronto Half as one team this fall"),
        ("Devotions", "Memorizing scripture one long run at a time")]
EVENT_HITS = [("Sat, Apr 18", "Easter Sunrise 5K")]
LISTING_HITS = [("Organization", "Lakeshore Runners Fellowship")]


def groups(*named):
    """Results under their headings: Stories, Events, Listings; a kind with none shows nothing."""
    out = ""
    for key, heading, rows in named:
        if rows:
            items = "".join(f"<li>{result(*r)}</li>" for r in rows)
            out += (f'<h2 class="search-panel__heading" id="{key}">{heading}</h2>'
                    f'<ul class="search-panel__results" aria-labelledby="{key}">{items}</ul>')
    return out


def found(uid):
    return ('<ul class="search-panel__topics" aria-label="Matching topics"><li><a class="search-panel__topic" href="#top">Running</a></li></ul>'
            '<p class="search-panel__status">Results</p>'
            + groups((f"{uid}-s", "Stories", HITS), (f"{uid}-e", "Events", EVENT_HITS), (f"{uid}-l", "Listings", LISTING_HITS)))


def panel(uid, *, term="", status="Latest stories", rows=LATEST, topics=(), body=None, h="24rem"):
    chips = "".join(f'<li><a class="search-panel__topic" href="#top">{t}</a></li>' for t in topics)
    chips = f'<ul class="search-panel__topics" aria-label="Matching topics">{chips}</ul>' if chips else ""
    items = "".join(f"<li>{result(*r)}</li>" for r in rows)
    value = f' value="{term}"' if term else ""
    body = body if body is not None else (f'{chips}<p class="search-panel__status">{status}</p>'
                                          + (f'<ul class="search-panel__results">{items}</ul>' if items else ""))
    inner = (f'<div class="search-panel__inner" role="search" aria-label="Site, example {uid}">'
             f'<label class="visually-hidden" for="{uid}-q">Search Christian Fitness</label>'
             f'<div class="search-panel__field">{icon("search", "icon--md")}<input class="search-panel__input" id="{uid}-q" type="search" '
             f'placeholder="Search stories, events and more"{value}></div>{body}</div>')
    return FRAME.format(h=h, inner=inner, label="")


WAIT = ('<div class="search-panel__wait"><span class="spinner"><span class="spinner__ring" aria-hidden="true"></span>'
        '<span>Searching…</span></span></div>')
FAILED = (f'<div class="search-panel__wait"><div class="inline-error" role="alert">{icon("alert-circle")}<div class="inline-error__body">'
          '<p class="inline-error__title">Search didn\'t work.</p><p>Your words are still here. Check your connection, then try again.</p>'
          '<button class="inline-error__retry" type="button">Try again</button></div></div></div>')

SPEC = {
    "lead": "Site search opens as a panel under the masthead: type, and matching topics, then the stories, events and listings closest in meaning, appear without leaving the page.",
    "meta": ["Status: new", "<code>role=\"search\"</code> disclosure", "Stories, events, listings and topics"],
    "overview": """<p>The search button at the far right of the <a href="masthead.html">masthead</a>'s topic row opens the panel and becomes Close search. Before anything is typed it lists the four latest stories; as the reader types it shows up to four topics whose name matches, then, each under its heading, up to six stories, four events and four listings closest in meaning to the words.</p>
<p>A signed-in member opens the same panel from the member topic row on stories and topic pages. It is a disclosure, not a dialog: the page stays readable and nothing is trapped.</p>""",
    "anatomy": {
        "figure": panel("an", term="run", body=found("an"), h="30rem"),
        "callouts": [(75, 18), (35, 31), (35, 42), (3, 50), (97, 50)],
        "parts": [
            ("Field", "<code>.search-panel__field</code>: icon and a large <code>type=\"search\"</code> input over a 2px rule."),
            ("Matching topics", "<code>.search-panel__topic</code> pills; absent when none match."),
            ("Status", "<code>.search-panel__status</code>: \"Latest stories\", \"Results\" or \"Nothing matches …\"."),
            ("Heading", "<code>.search-panel__heading</code>: Stories, Events or Listings, naming the list below it."),
            ("Kicker", "<code>.search-panel__kicker</code>: a story's topic, an event's date or a listing's kind."),
            ("Result", "<code>.search-panel__result</code>, one link per story, event or listing."),
        ],
    },
    "variants": "<h3>Latest stories</h3>" + ex(panel("v1"), "Nothing typed yet.", True)
    + "<h3>Results</h3>" + ex(panel("v2", term="run", body=found("v2"), h="30rem"), "Topics, then stories, events and listings, each under its heading.", True)
    + "<h3>No results</h3>" + ex(panel("v3", term="pickleball", status="Nothing matches “pickleball”", rows=[], h="9rem"), "The status names the words typed.", True),
    "sizes": "<p>One size: full width under the masthead, content up to <code>--layout-measure</code>; at most the height left under the masthead, scrolling inside itself.</p>",
    "states": {
        "intro": "<p>Latest, results and no results above; loading and failed below. The field stays editable in all of them.</p>",
        "matrix": matrix([("Default", ""), ("Hover", ' data-state="hover"'), ("Focus", ' data-state="focus"')], [
            ("Topic pill", '<a class="search-panel__topic" href="#top"{a}>Running</a>'),
            ("Result", result("Running", "Twelve GTA churches will run the Toronto Half", "{a}")),
        ]) + "<h3>Loading</h3>" + ex(panel("st1", term="run", body=WAIT, h="12rem"), "A spinner under the field.")
        + "<h3>Failed</h3>" + ex(panel("st2", term="run", body=FAILED, h="16rem"), "The words stay, with Try again."),
        "themes": themes(panel("th", term="run", body=found("th"), h="30rem"), "block"),
        "notes": "<ul><li>The focused field turns its rule to <code>--color-focus-ring</code> and doubles it, in place of an outline around the input.</li></ul>",
    },
    "responsive": "<ul><li><b>Below 640px</b>: each result stacks its topic over its title; padding 16px.</li><li><b>From 640px</b>: the topic sits in a fixed column beside the title; padding 24px.</li></ul>",
    "theming": "<p>Surface <code>--color-bg-surface-raised</code> with <code>--shadow-3</code>; pills <code>--color-accent-subtle</code> with <code>--color-fg-accent</code>.</p>",
    "accessibility": {
        "pattern": "<p>The button carries <code>aria-expanded</code> and <code>aria-controls</code>. The panel is a <code>role=\"search\"</code> landmark. The status line is a live region (<code>role=\"status\"</code>), so results are announced without moving focus.</p>",
        "keys": [
            (kbd("Enter") + " / " + kbd("Space"), "On the search button, opens or closes the panel."),
            (kbd("Tab"), "From the field through the topic pills, then the results, kind by kind."),
            (kbd("Esc"), "Closes the panel and returns focus to the search button."),
        ],
        "focus": "<p>Opening moves focus to the field. Closing returns it to the button.</p>",
        "labelling": "<p>The input has a hidden label, \"Search Christian Fitness\"; the placeholder is a hint only. The button's name is \"Search\", then \"Close search\".</p>",
        "pairs": [
            ("Result title", "--color-fg-default", "--color-bg-surface-raised", 4.5),
            ("Kicker", "--color-fg-accent", "--color-bg-surface-raised", 4.5),
            ("Heading", "--color-fg-muted", "--color-bg-surface-raised", 4.5),
            ("Status and placeholder", "--color-fg-muted", "--color-bg-surface-raised", 4.5),
            ("Topic pill", "--color-fg-accent", "--color-accent-subtle", 4.5),
            ("Focused rule", "--color-focus-ring", "--color-bg-surface-raised", 3),
        ],
        "motion": "<p>Fades in over <code>--duration-base</code>; reduced motion shows it at once.</p>",
        "touch": "<p>The field, pills and results are at least 44px tall.</p>",
    },
    "content": "<ul><li>Placeholder: \"Search stories, events and more\".</li><li>Headings: \"Stories\", \"Events\", \"Listings\"; a kind with no result has no heading.</li><li>An event's kicker is its date (\"Sat, Apr 18\"); a listing's, its kind.</li><li>No results: \"Nothing matches “…”\", with the reader's words as text, never as HTML.</li></ul>",
    "dodont": [
        ("do", panel("do1", term="pickleball", status="Nothing matches “pickleball”", rows=[], h="9rem"), "Keep the words and say nothing matched."),
        ("dont", panel("dont1", term="pickleball", body="", h="7rem"), "An empty panel: the reader cannot tell a miss from a wait."),
        ("do", panel("do2", term="run", body=FAILED, h="16rem"), "A failure keeps the words and offers a retry."),
        ("dont", panel("dont2", term="run", status="Error: request failed (500)", rows=[], h="9rem"), "The server's own words."),
    ],
    "tokens": [
        ("Surface / shadow", "--color-bg-surface-raised / --shadow-3", "value"),
        ("Content width", "--layout-measure", "value"),
        ("Field type", "--font-size-xl / --font-weight-semibold", "value"),
        ("Rule", "--border-width-thick", "value"),
        ("Pill", "--color-accent-subtle / --color-fg-accent", "color"),
        ("Kicker column", "--size-thumb-story", "value"),
    ],
    "code": {
        "snippet": '''<div class="search-panel" id="site-search-panel">
  <div class="search-panel__inner" role="search" aria-label="Site">
    <label class="visually-hidden" for="site-search">Search Christian Fitness</label>
    <div class="search-panel__field">
      <svg class="icon icon--md" aria-hidden="true">…</svg>
      <input class="search-panel__input" id="site-search" type="search" placeholder="Search stories, events and more">
    </div>
    <ul class="search-panel__topics" aria-label="Matching topics"><li><a class="search-panel__topic" href="/topics/running">Running</a></li></ul>
    <p class="search-panel__status" role="status">Results</p>
    <h2 class="search-panel__heading" id="search-stories">Stories</h2>
    <ul class="search-panel__results" aria-labelledby="search-stories">
      <li><a class="search-panel__result" href="/stories/…"><span class="search-panel__kicker">Running</span><span class="search-panel__title">…</span></a></li>
    </ul>
    <h2 class="search-panel__heading" id="search-events">Events</h2>
    <ul class="search-panel__results" aria-labelledby="search-events">…</ul>
  </div>
</div>''',
        "classes": [
            ("<code>.search-panel</code> <code>__inner</code> <code>__field</code> <code>__input</code>", "The panel and its field."),
            ("<code>__topics</code> <code>__topic</code>", "Matching topics."),
            ("<code>__status</code> <code>__heading</code> <code>__results</code> <code>__result</code> <code>__kicker</code> <code>__title</code>", "The lists, one per kind."),
            ("<code>__wait</code>", "Holds the spinner or the inline error."),
        ],
    },
    "sources": {
        "mocks": [
            mock("pages/landing/search", "latest stories"),
            mock("pages/landing/search-results", "topics, stories, events and listings"),
            mock("pages/landing/search-no-results", "no match"),
            mock("pages/landing/search-loading", "searching"),
            mock("pages/landing/search-failed", "failed, with retry"),
            mock("pages/topic-landing/member-search", "a member's search"),
        ],
        "drift": "The frame searches stories it already holds, so loading and failed are derived for a server search. Results are links, not the frame's buttons.",
    },
}
