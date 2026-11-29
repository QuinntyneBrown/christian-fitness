from dslib import ex, icon, kbd, mock, themes


def out(host):
    return (f'<a class="text-link" href="#" target="_blank" rel="noopener noreferrer">Source: {host}'
            f'{icon("external-link", "link__external")}<span class="visually-hidden"> (opens in a new tab)</span></a>')


def note(host="harbourfrontrunners.example", text="", correction=False, hint=""):
    lead = f'<p class="source-note__text">{text}</p>' if text else ""
    fix = '<a class="text-link" href="#">Ask for a correction or removal</a>' if correction else ""
    tip = f'<p class="source-note__hint">{hint}</p>' if hint else ""
    links = (out(host) if host else "") + fix
    return f'<div class="source-note">{lead}<p class="source-note__links">{links}</p>{tip}</div>'


SOURCE_ONLY = note()
SOURCED_PRO = note(
    "leslievillephysio.example",
    "Listed by CF Team from their public page. They didn't apply and have no account here, and Christian Fitness doesn't endorse them.",
    True, "Name the professional in your note.")
LONG = note("our-coaches.north-york-community-strength-and-conditioning.example",
            "Listed by CF Team from public pages. Verified means we confirmed it exists from those sources; it isn't an endorsement.",
            True, "Name the listing in your note.")
NARROW = '<div class="w-80">{c}</div>'

SPEC = {
    "lead": "Where a page's facts came from: a source link that leaves the app, what the page is, and how to ask for a correction.",
    "meta": ["Status: new", "Links <code>&lt;a&gt;</code>", "Events, Services, Directory"],
    "overview": """<p>Some events, professionals and listings come from public pages rather than from the people themselves. The source note says so where they are shown: an optional sentence (what this is and what it is not), a <b>Source</b> link that names its host and opens in a new tab, and, for a person or a listing, <b>Ask for a correction or removal</b>, which opens <a href="steps.html">Send feedback</a> as a correction.</p>
<p>Use the <a href="link.html">link</a> alone for a website a listing publishes about itself.</p>""",
    "anatomy": {
        "figure": NARROW.format(c=SOURCED_PRO),
        "callouts": [(30, 18), (30, 58), (30, 76), (30, 92)],
        "parts": [
            ("Statement", "<code>.source-note__text</code>: muted, 14px; left out under an event, whose organizer line already says it."),
            ("Source link", "A <a href=\"link.html\">text link</a> reading \"Source: <i>host</i>\" with the out-arrow and the hidden words \"(opens in a new tab)\". Only an https address with a host is linked; otherwise there is no link."),
            ("Correction link", "A text link to Send feedback, chosen as a correction."),
            ("Hint", "<code>.source-note__hint</code>: says what the note should name."),
        ],
    },
    "variants": ex(NARROW.format(c=SOURCE_ONLY), "Source only: under another organizer's sign-up link (event-detail/external).", True)
    + ex(NARROW.format(c=SOURCED_PRO), "A professional listed from their public page (services/sourced).", True)
    + ex(NARROW.format(c=LONG), "A long host wraps anywhere and never widens the page (services/sourced-long, listing-profile/sourced).", True),
    "sizes": "<p>One size: 14px text, 16px between the statement and the links, and 24px between two links so their 44px touch targets do not overlap.</p>",
    "states": {
        "intro": "<p>Its links have the link's hover and focus states; there is no active or disabled state. With neither a statement, a host nor a correction link there is no note.</p>",
        "matrix": '<div class="ds-matrix"><table><thead><tr><th scope="col">State</th><th scope="col">Source note</th></tr></thead><tbody>'
        + f'<tr><th scope="row">Default</th><td>{SOURCE_ONLY}</td></tr>'
        + f'<tr><th scope="row">No safe source address</th><td>{note("", "Listed by CF Team from their public page.", True)}</td></tr>'
        + "</tbody></table></div>",
        "themes": themes(NARROW.format(c=SOURCED_PRO)),
        "notes": "<ul><li>A source that is not an https address is never linked.</li></ul>",
    },
    "responsive": "<p>It fills its column. Links stack, one to a line, and a long host name breaks anywhere.</p>",
    "theming": "<p>Statement and hint read <code>--color-fg-muted</code>; the links <code>--color-fg-accent</code>.</p>",
    "accessibility": {
        "pattern": "<p>Plain paragraphs and links. The source link's name holds the host and \"(opens in a new tab)\"; the arrow is decorative.</p>",
        "keys": [(kbd("Tab"), "Moves to the source link, then the correction link."), (kbd("Enter"), "Follows the link.")],
        "focus": "<p>The shared focus ring.</p>",
        "labelling": "<p>\"Source: harbourfrontrunners.example (opens in a new tab)\".</p>",
        "pairs": [
            ("Statement", "--color-fg-muted", "--color-bg-surface", 4.5),
            ("Link", "--color-fg-accent", "--color-bg-surface", 4.5),
            ("Link on canvas", "--color-fg-accent", "--color-bg-canvas", 4.5),
        ],
        "motion": "<p>None.</p>",
        "touch": "<p>Each link grows to 44 × 44px on coarse pointers; 24px between them keeps the targets apart.</p>",
    },
    "content": """<ul>
<li>\"Source: <i>host</i>\", without \"www.\".</li>
<li>Say what the listing is and is not: \"Listed by CF Team from their public page. They didn't apply and have no account here, and Christian Fitness doesn't endorse them.\"</li>
<li>Never say \"unverified\", and never claim a listed professional applied, was credential-checked, is Christian or is endorsed.</li>
</ul>""",
    "dodont": [
        ("do", NARROW.format(c=SOURCE_ONLY), "Name the host the link goes to."),
        ("dont", '<div class="source-note"><p class="source-note__links"><a class="text-link" href="#">Click here</a></p></div>', "Says nothing about where it goes or that it leaves the app."),
    ],
    "tokens": [
        ("Statement, hint", "--color-fg-muted", "color"),
        ("Links", "--color-fg-accent", "color"),
        ("Top margin / gap / link gap", "--space-5 / --space-4 / --space-6", "value"),
        ("Text size", "--font-size-sm", "value"),
    ],
    "code": {
        "snippet": '''<div class="source-note">
  <p class="source-note__text">Listed by CF Team from their public page. …</p>
  <p class="source-note__links">
    <a class="text-link" href="https://leslievillephysio.example/" target="_blank" rel="noopener noreferrer">Source: leslievillephysio.example<svg class="icon link__external" aria-hidden="true">…</svg><span class="visually-hidden"> (opens in a new tab)</span></a>
    <a class="text-link" href="/feedback?about=page%3Aservices%2F%3Aid&amp;kind=correction">Ask for a correction or removal</a>
  </p>
  <p class="source-note__hint">Name the professional in your note.</p>
</div>''',
        "classes": [("<code>.source-note</code> <code>__text</code> <code>__links</code> <code>__hint</code>", "The note, its statement, its links and what to say.")],
    },
    "sources": {
        "mocks": [
            mock("pages/event-detail/external", "source only"),
            mock("pages/event-detail/external-no-price", "long host"),
            mock("pages/services/sourced", "professional"),
            mock("pages/services/sourced-long", "long host"),
            mock("pages/listing-profile/sourced", "directory listing"),
        ],
        "drift": "<p>None.</p>",
    },
}
