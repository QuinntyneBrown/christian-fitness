"""Member web app: public pages, auth, signed-in screens and system pages.
Layout and copy follow the Magic Patterns prototype "Christian Fitness" frame for frame."""
from __future__ import annotations

from cf_data import (EXTERNAL_EVENT, EXTERNAL_LONG, SEE_ORGANIZER, SOURCED_LONG, SOURCED_PRO, CONVERSATIONS, CV, EV, EVENT_CATEGORIES, EVENTS, INTERESTS, LS, ME, MEMBER_EVENTS, MICHAEL, MOST_READ,
                     NEWSLETTER, SCHEDULE, SERIES, SERVICE_CATEGORIES, SERVICES, SR, STORIES, SV,
                     LISTINGS, PUBLIC_STORIES, TOPIC_LABEL, stories_for, topic_of)
from cf_ui import (CUR, avatar, busy_label, document, empty_block, error_block, error_summary, field, form_alert,
                   google_button, google_g, href, icon, image, listing_mark, loading_region, lockup, member_shell, note,
                   or_divider, public_shell, screen, seal, service_avatar, banner, topic_href, verified_badge)

SRC = "Magic Patterns · prototype Christian Fitness · frame "


def ev_link(e: dict) -> str:
    if e["id"] == "c25k-week-3":
        return href("event-detail", "session")
    return href("event-detail", "default" if e["registered"] else "unregistered")


def conv_link(c: dict) -> str:
    return href("messages", {"okafor": "direct"}.get(c["id"], "default"))


def svc_link(s: dict) -> str:
    return href("services", {"lee": "selected"}.get(s["id"], "default"))


# ===========================================================================
# Landing: the news front page
# ===========================================================================
def story_link(st: dict) -> str:
    return href("story", {"sabbath-rest": "plain", "how-we-vet-every-listing": "vetting"}.get(st["id"], "default"))


def story_meta(st: dict) -> str:
    return f'<p class="story__meta">{st["author"]} · {st["ago"]}</p>'


def top_stories() -> str:
    lead, stack = STORIES[0], STORIES[1:5]
    heads = "".join(f"""<li class="headline">
            <div class="headline__body">
              <p class="story__section">{topic_of(st)}</p>
              <h2 class="headline__title"><a class="story-link" href="{story_link(st)}">{st["title"]}</a></h2>
              {story_meta(st)}
            </div>
            {image(st["image"], "headline__image")}
          </li>""" for st in stack)
    return f"""<section class="top-stories" aria-label="Top stories">
        <article class="story-lead">
          {image(lead["image"], "story-lead__image")}
          <p class="story__section story-lead__section">{topic_of(lead)}</p>
          <h1 class="story-lead__title"><a class="story-link" href="{story_link(lead)}">{lead["title"]}</a></h1>
          <p class="story-lead__dek">{lead["dek"]}</p>
          <p class="story__meta story-lead__meta"><strong>{lead["author"]}</strong> · {lead["ago"]}</p>
        </article>
        <ul class="headline-list">{heads}</ul>
      </section>"""


def river(stories, title: str, *, tag: str = "h2") -> str:
    rows = "".join(f"""<li class="story-row">
              <div class="story-row__body">
                <p class="story__section">{topic_of(st)} <span class="story__ago">· {st["ago"]}</span></p>
                <h3 class="story-row__title"><a class="story-link" href="{story_link(st)}">{st["title"]}</a></h3>
                {f'<p class="story-row__dek">{st["dek"]}</p>' if st.get("dek") else ""}
                <p class="story__meta">{st["author"]}</p>
              </div>
              {image(st["image"], "story-row__image")}
            </li>""" for st in stories)
    return f"""<{tag} class="display river__title">{title}</{tag}>
          <ul class="river__list">{rows}</ul>"""


def rail_events(events=None) -> str:
    events = MEMBER_EVENTS[:4] if events is None else events
    rows = "".join(f"""<li><a class="event-row" href="{href("join")}">
                <div class="event-row__date"><p class="event-row__month">{e["month"]}</p><p class="event-row__day">{e["day"]}</p></div>
                <div class="event-row__body"><p class="event-row__title">{e["title"]}</p><p class="event-row__meta">{e["weekday"]} {e["time"]} · {e["area"]}</p></div>
              </a></li>""" for e in events)
    return f'<ul class="list-divided">{rows}</ul>'


# Topics that get a row of three stories near the foot of the front page.
FRONT_TOPICS = ["training", "life-stages", "faith-body"]


def topic_rows() -> str:
    out = []
    for hub in FRONT_TOPICS:
        cards = "".join(f"""<li><a class="story-card" href="{story_link(x)}">
              {image(x["image"], "story-card__image")}
              <span class="story__section story-card__section">{topic_of(x)}</span>
              <span class="story-card__title">{x["title"]}</span>
              <span class="story__meta">{x["author"]} · {x["ago"]}</span>
            </a></li>""" for x in stories_for(hub)[:3])
        label = TOPIC_LABEL[hub]
        out.append(f"""<section class="topic-row" aria-labelledby="row-{hub}">
          <div class="topic-row__head">
            <h2 class="display topic-row__title" id="row-{hub}"><a href="{topic_href(hub)}">{label}</a></h2>
            <a class="topic-row__all" href="{topic_href(hub)}">See all<span class="visually-hidden"> {label}</span> {icon("arrow-right")}</a>
          </div>
          <ul class="topic-row__list">{cards}</ul>
        </section>""")
    return f'<div class="topic-rows">{"".join(out)}</div>'


def landing(top: str, stories: str, *, events: str | None = None, most_read: str = "shown", search: str = "",
            rows: bool = True) -> str:
    ranked = "".join(f'<li><span class="ranked__n" aria-hidden="true">{i}</span><p class="ranked__title"><a href="{href("story", "default")}">{t}</a></p></li>'
                     for i, t in enumerate(MOST_READ, 1))
    most_read_html = {
        "shown": f"""<section aria-labelledby="rail-most-read">
          <h2 class="display rule-title" id="rail-most-read">Most read</h2>
          <ol class="ranked">{ranked}</ol>
        </section>""",
        "loading": """<section aria-labelledby="rail-most-read">
          <h2 class="display rule-title" id="rail-most-read">Most read</h2>
          <div aria-busy="true" aria-live="polite"><p class="visually-hidden">Loading most read</p>
          <ol class="ranked">""" + """<li><span class="skeleton skeleton--text-sm w-10"></span><span class="skeleton skeleton--text w-90"></span></li>""" * 5 + """</ol></div>
        </section>""",
        "hidden": "",
    }[most_read]
    return public_shell(f"""    {top}
    <div class="news{'' if top.strip() else ' news--flush'}">
      <section class="river" aria-label="Stories">
          {stories}
      </section>
      <aside class="rail" aria-label="Join, events and newsletter">
        <div class="join-card">
          <p class="display join-card__title">Life to the full.</p>
          <p class="join-card__text">A Christian community for health in body and spirit. Find events, train with friends, and find health and fitness professionals in the GTA.</p>
          <a class="btn btn--inverse" href="{href("join")}">Join the community {icon("arrow-right")}</a>
        </div>
        <section aria-labelledby="rail-events">
          <h2 class="display rule-title" id="rail-events">Upcoming events</h2>
          {events if events is not None else rail_events()}
        </section>
        <section class="newsletter-box" aria-labelledby="rail-newsletter">
          <h2 class="display newsletter-box__title" id="rail-newsletter">{NEWSLETTER["name"]}</h2>
          <p class="newsletter-box__text">The week’s stories and events in one email. {NEWSLETTER["cadence"]}.</p>
          <form class="newsletter-box__form" action="{href("subscribe")}">
            <label class="visually-hidden" for="rail-email">Email address</label>
            <input class="input input--pill" id="rail-email" name="email" type="email" autocomplete="email" placeholder="you@example.com">
            <button class="btn btn--primary" type="submit">Subscribe free</button>
          </form>
          <a class="text-link text-link--quiet newsletter-box__rss" href="{href("subscribe", "default", "rss")}">{icon("rss")} Or follow by RSS</a>
        </section>
        {most_read_html}
      </aside>
    </div>
    {topic_rows() if rows else ""}
    <section class="verse" aria-label="Scripture">
      <div class="verse__inner">
        {seal("verse", light=True, uid="landing-seal")}
        <blockquote>
          <p class="verse__quote">“I came that they may have life and have it abundantly.”</p>
          <cite class="verse__cite">John 10:10</cite>
        </blockquote>
      </div>
    </section>
""", search=search)


s = screen("landing", "page", "Landing", route="/", source=SRC + "Landing (m6TmegBz1WUe34iTU1vouC)", group="Public",
           requirements=["L2-001", "L2-002", "L2-088", "L2-090"])


@s("default", "The news front page, Latest: one lead story and four headlines, the latest stories, and a rail with Join, upcoming events, the newsletter and most read.")
def _():
    return landing(top_stories(), river(STORIES[5:], "The latest"))


@s("loading", "Landing while stories and events load: the masthead, topic menu and Join card are static; stories, event rows and Most read show skeletons; Most read loads with the stories, from the same request.")
def _():
    lead = ('<div class="top-stories"><div class="story-lead skeleton-stack"><span class="skeleton skeleton--block skeleton--image-16x9"></span>'
            '<span class="skeleton skeleton--text-sm w-20"></span><span class="skeleton skeleton--title-lg"></span>'
            '<span class="skeleton skeleton--text w-90"></span><span class="skeleton skeleton--text-sm w-30"></span></div>'
            '<ul class="headline-list">' + ('<li class="headline"><div class="headline__body skeleton-stack">'
            '<span class="skeleton skeleton--text-sm w-20"></span><span class="skeleton skeleton--text w-90"></span>'
            '<span class="skeleton skeleton--text-sm w-40"></span></div><span class="skeleton skeleton--tile"></span></li>' * 4) + '</ul></div>')
    rows = ('<li class="story-row"><div class="story-row__body skeleton-stack"><span class="skeleton skeleton--text-sm w-30"></span>'
            '<span class="skeleton skeleton--title"></span><span class="skeleton skeleton--text w-80"></span></div>'
            '<span class="skeleton skeleton--tile"></span></li>')
    ev = ('<li class="event-row"><span class="skeleton skeleton--date"></span><div class="event-row__body skeleton-stack">'
          '<span class="skeleton skeleton--text w-55"></span><span class="skeleton skeleton--text-sm w-80"></span></div></li>')
    return landing('<h1 class="visually-hidden">Christian Fitness news</h1>' + loading_region("Loading top stories", lead),
                   loading_region("Loading stories", f'<h2 class="display river__title">The latest</h2><ul class="river__list">{rows * 3}</ul>'),
                   events=loading_region("Loading upcoming events", f'<ul class="list-divided">{ev * 4}</ul>'), most_read="loading", rows=False)


@s("empty", "Nothing published yet: no stories and no events. Each list says so and the page still invites joining and subscribing.")
def _():
    return landing("", '<h1 class="display river__title">The latest</h1><p class="river__empty">No stories yet. Check back soon.</p>',
                   events='<p class="rail__empty">No events posted yet. Check back soon.</p>', rows=False)


@s("error", "Stories failed to load: the story area offers a retry; upcoming events, the newsletter box and the rest of the page work.")
def _():
    err = f"""<h1 class="display river__title">The latest</h1>
          <div class="inline-error" role="alert">
            {icon("alert-circle")}
            <div class="inline-error__body"><p class="inline-error__title">Stories didn't load.</p><p>Check your connection, then try again.</p>
            <button type="button" data-mock-href="default.html">Try again</button></div>
          </div>"""
    return landing("", err, rows=False)


@s("events-error", "Upcoming events failed to load while stories worked: the rail's list offers a retry in place.")
def _():
    err = f"""<div class="inline-error" role="alert">
            {icon("alert-circle")}
            <div class="inline-error__body"><p class="inline-error__title">Upcoming events didn't load.</p><p>Check your connection, then try again.</p>
            <button type="button" data-mock-href="default.html">Try again</button></div>
          </div>"""
    return landing(top_stories(), river(STORIES[5:], "The latest"), events=err)


@s("most-read-empty", "Derived: nothing has been read enough to rank yet, so the Most read section is hidden, heading and all; the rest of the rail stays.")
def _():
    return landing(top_stories(), river(STORIES[5:], "The latest"), most_read="hidden") + note(
        "Most read comes back in the stories response. Empty: the section is hidden, not shown blank.", "top: 5rem; left: 1rem;")


@s("most-read-failed", "Derived: Most read could not load with the stories: the section is hidden and nothing else on the page breaks, with no error shown for it.")
def _():
    return landing(top_stories(), river(STORIES[5:], "The latest"), most_read="hidden") + note(
        "Failed: the section is hidden and the stories, events and newsletter box work as usual; nothing is announced.", "top: 5rem; left: 1rem;")


def feed_end(kind: str, capped: str = "") -> str:
    """Under a paged list of stories: More stories, loading it, its failure, or the cap (L2-001 AC11, L2-089 AC3)."""
    inner = {
        "more": '<button class="btn btn--secondary" type="button" data-mock-href="more-stories-loading.html">More stories</button>',
        "loading": ('<span class="spinner" role="status"><span class="spinner__ring" aria-hidden="true"></span>'
                    '<span>Loading more stories…</span></span>'),
        "failed": ('<div class="inline-error" role="alert">' + icon("alert-circle") +
                   '<div class="inline-error__body"><p class="inline-error__title">More stories didn\'t load.</p>'
                   '<p>The ones above are still here.</p><button class="inline-error__retry" type="button">Try again</button></div></div>'),
        "capped": f"<p>{capped}</p>",
    }[kind]
    return f'<div class="feed-end">{inner}</div>'


@s("more-stories", "The river shows its first 12 stories; \"More stories\" loads the next 12 (L2-037).")
def _():
    return landing(top_stories(), river(STORIES[5:], "The latest") + feed_end("more")) + note(
        "12 stories in the river, then More stories: 12 more each time.", "top: 5rem; left: 1rem;")


@s("more-stories-loading", "More stories pressed: the next 12 are on their way, a spinner under the stories; the button is gone until they arrive.")
def _():
    return landing(top_stories(), river(STORIES[5:], "The latest") + feed_end("loading"))


@s("more-stories-failed", "The next 12 did not load: the stories stay, with Try again under them.")
def _():
    return landing(top_stories(), river(STORIES[5:], "The latest") + feed_end("failed"))


@s("river-capped", "60 stories shown: the river stops with a note pointing to the topics, since more would slow the page (L2-037).")
def _():
    return landing(top_stories(), river(STORIES[5:], "The latest")
                   + feed_end("capped", "That's the latest 60 stories. Choose a topic to see older ones."))


def search_panel(term: str = "", *, state: str = "ready", close: str = "default.html", member: bool = False) -> str:
    """Site search under the masthead: topics by name, then stories, events and listings close in meaning
    (L2-090, L2-091), or the latest stories. The mock stands in for meaning with words in the text."""
    t = term.lower()
    topics = [i for i, label in TOPIC_LABEL.items() if t and t in label.lower()][:4]
    hits = ([x for x in PUBLIC_STORIES if t in f'{x["title"]} {x.get("dek", "")}'.lower()][:6]
            if t else PUBLIC_STORIES[:4])
    events = [e for e in EVENTS if t and t in f'{e["title"]} {e["summary"]}'.lower()][:4]
    listings = [x for x in LISTINGS if t and t in f'{x["name"]} {x["tagline"]} {x["about"]}'.lower()][:4]
    chips = "".join(f'<li><a class="search-panel__topic" href="{topic_href(i)}">{TOPIC_LABEL[i]}</a></li>' for i in topics)
    chips_html = f'<ul class="search-panel__topics" aria-label="Matching topics">{chips}</ul>' if chips else ""

    def row(link: str, kicker: str, title: str) -> str:
        return (f'<li><a class="search-panel__result" href="{link}"><span class="search-panel__kicker">{kicker}</span>'
                f'<span class="search-panel__title">{title}</span></a></li>')

    def group(key: str, heading: str, rows: list[str]) -> str:
        if not rows:
            return ""
        return (f'<h2 class="search-panel__heading" id="search-{key}">{heading}</h2>'
                f'<ul class="search-panel__results" aria-labelledby="search-{key}">{"".join(rows)}</ul>')

    join = href("join")
    story_rows = [row(story_link(x), topic_of(x), x["title"]) for x in hits]
    event_rows = [row(href("event-detail", "default") if member else join, f'{e["weekday"]}, {e["month"]} {e["day"]}', e["title"])
                  for e in events]
    listing_rows = [row(href("listing-profile", "default") if member else join, x["kind"], x["name"]) for x in listings]
    if not t:
        body = ('<p class="search-panel__status" role="status">Latest stories</p>'
                f'<ul class="search-panel__results">{"".join(story_rows)}</ul>')
    elif story_rows or event_rows or listing_rows:
        body = (f'{chips_html}<p class="search-panel__status" role="status">Results</p>'
                + group("stories", "Stories", story_rows) + group("events", "Events", event_rows)
                + group("listings", "Listings", listing_rows))
    else:
        body = f'{chips_html}<p class="search-panel__status" role="status">Nothing matches “{term}”</p>'
    if state == "loading":
        body = ('<div class="search-panel__wait"><span class="spinner" role="status"><span class="spinner__ring" aria-hidden="true"></span>'
                '<span>Searching…</span></span></div>')
    if state == "failed":
        body = ('<div class="search-panel__wait"><div class="inline-error" role="alert">' + icon("alert-circle") +
                '<div class="inline-error__body"><p class="inline-error__title">Search didn\'t work.</p>'
                '<p>Your words are still here. Check your connection, then try again.</p>'
                '<button class="inline-error__retry" type="button" data-mock-href="search-results.html">Try again</button></div></div></div>')
    value = f' value="{term}"' if term else ""
    return f"""<div class="search-panel" id="site-search-panel" data-escape-href="{close}">
      <div class="search-panel__inner" role="search" aria-label="Site">
        <label class="visually-hidden" for="site-search">Search Christian Fitness</label>
        <div class="search-panel__field">
          {icon("search", "icon--md")}
          <input class="search-panel__input" id="site-search" type="search" name="q" autocomplete="off" placeholder="Search stories, events and more"{value} autofocus>
        </div>
        {body}
      </div>
    </div>"""


def searching(term: str = "", *, state: str = "ready") -> str:
    return landing(top_stories(), river(STORIES[5:], "The latest"), search=search_panel(term, state=state))


@s("search", "Search opened from the button at the far right of the topic row: the field has focus and the four latest stories show under it. The button is now Close search; Escape closes too.")
def _():
    return searching()


@s("search-results", "Typing \"run\": up to four matching topics as pills, then the stories (six), events (four) and listings (four) closest in meaning, each under its heading; a visitor's event or listing leads to Join.")
def _():
    return searching("run")


@s("search-no-results", "Derived from the frame: nothing matches: the status line names the words typed; the field keeps them.")
def _():
    return searching("pickleball")


@s("search-loading", "Derived: results are on their way: a spinner under the field, which stays editable.")
def _():
    return searching("run", state="loading")


@s("search-failed", "Derived: the search request failed: the words stay, with Try again under the field.")
def _():
    return searching("run", state="failed")


# ===========================================================================
# Auth layout (Join, Sign in, Forgot / Reset password)
# ===========================================================================
def auth(form: str) -> str:
    points = "".join(f'<li>{icon("check")}{t}</li>' for t in [
        "Register for runs, workouts and retreats", "Chat with your event groups", "Find health and fitness professionals in the GTA"])
    return f"""<div class="auth">
  <aside class="auth__brand" aria-label="Christian Fitness">
    {lockup(href("landing"), light=True)}
    <div class="auth__mark">
      {seal("hero", light=True, uid="auth-seal")}
      <p class="display auth__claim">Health in body and spirit, together.</p>
    </div>
    <ul class="auth__points">{points}</ul>
  </aside>
  <main id="main" class="auth__main">
{form}
  </main>
</div>"""


def interests(picked=("Running", "Strength"), disabled: bool = False) -> str:
    d = " disabled" if disabled else ""
    chips = "".join(f'<button class="interest" type="button" aria-pressed="{"true" if i in picked else "false"}"{d}>{i}</button>'
                    for i in INTERESTS)
    return f'<fieldset><legend class="field__legend">What are you into?</legend><div class="interest-list">{chips}</div></fieldset>'


def join_form(*, email_error: str = "", busy: bool = False, alert: str = "", errors: dict | None = None,
              values: dict | None = None, google: bool = False, redirecting: bool = False,
              age_checked: bool = True, age_error: bool = False) -> str:
    ro = busy
    errors = errors or {}
    v = {"name": ME["name"], "email": ME["email"], "password": "abundantlife", "church": ME["church"], **(values or {})}
    email_err = email_error or errors.get("email", "")
    submit = (f'<button class="btn btn--primary btn--lg btn--block auth__submit" type="submit" disabled aria-busy="true">{busy_label("Creating your profile…")}</button>'
              if busy else '<button class="btn btn--primary btn--lg btn--block auth__submit" type="submit">Create profile</button>')
    if google:
        # Came back from Google: the account is the identity, so there is no email or password to type.
        sso = f"""<div class="sso-account">
        <span class="avatar" aria-hidden="true">{ME["name"][0]}</span>
        <div class="sso-account__body">
          <p class="sso-account__email">{v["email"]}</p>
          <p class="sso-account__via">{google_g("sm")} Signing in with Google</p>
        </div>
        <a class="sso-account__change" href="{href("join")}">Change<span class="visually-hidden"> how you sign in</span></a>
      </div>"""
        fields = f"""{field("Name", "name", v["name"], autocomplete="name", hint="From your Google account — change it if you like", error=errors.get("name", ""), readonly=ro)}
        {field("Home church", "church", v["church"], hint="Optional — helps you find people nearby", error=errors.get("church", ""), readonly=ro)}"""
        title, lead = "Finish your profile", "Google filled in the basics. Tell us a little more."
    else:
        sso = f"""<div class="auth__sso">
        {google_button("Sign up with Google", loading=redirecting, to=href("google-account-chooser", "join"), disabled=busy)}
        {or_divider()}
      </div>"""
        fields = f"""{field("Name", "name", v["name"], autocomplete="name", error=errors.get("name", ""), readonly=ro)}
        {field("Email", "email", v["email"], type_="email", autocomplete="email", error=email_err, readonly=ro)}
        {field("Password", "password", v["password"], type_="password", autocomplete="new-password", hint="At least 8 characters", error=errors.get("password", ""), readonly=ro)}
        {field("Home church", "church", v["church"], hint="Optional — helps you find people nearby", error=errors.get("church", ""), readonly=ro)}"""
        title, lead = "Create your profile", "Free for everyone. Takes about a minute."
    # L2-003 AC12: a required confirmation, never pre-ticked; no date of birth is asked or kept.
    age_msg = "Confirm you're 16 or older to create a profile"
    age_attrs = (" checked" if age_checked and not age_error else "") + (" disabled" if busy else "")
    if age_error:
        age_attrs += ' aria-invalid="true" aria-describedby="f-age-error"'
    age = (f'<div class="field"><label class="check check--ui"><input class="check__box" id="f-age" name="age16" type="checkbox" required{age_attrs}> '
           f"I'm 16 or older</label>" + (f'<span class="field__error" id="f-age-error">{age_msg}</span>' if age_error else "") + "</div>")
    if age_error:
        alert = '<div class="auth__alert">' + error_summary("1 thing to fix", [(age_msg, "f-age")]) + "</div>"
    return f"""    <form class="auth__form" action="{href("home")}" novalidate>
      <h1 class="display auth__title">{title}</h1>
      <p class="auth__lead">{lead}</p>
      {alert}
      {sso}
      <div class="auth__fields{' auth__fields--after-sso' if not google else ''}">
        {fields}
        {interests(disabled=busy)}
        {age}
      </div>
      {submit}
      <p class="auth__terms">By creating a profile you agree to our <a class="link" href="{href("terms")}">Terms of Service</a> and <a class="link" href="{href("privacy")}">Privacy Policy</a>.</p>
      <p class="auth__alt">Already a member? <a href="{href("sign-in")}">Sign in</a></p>
    </form>"""


s = screen("join", "page", "Join", route="/join", source=SRC + "Join (owKTeNTEtw5hx1TDVR7CTy)", group="Public",
           not_applicable={"loading": "Static form; nothing loads before it renders.",
                           "empty": "A form, not a collection."})


@s("default", "Create a profile: Sign up with Google, or name, email, password, optional home church and interests.")
def _():
    return auth(join_form(age_checked=False))


@s("redirecting", "Sign up with Google pressed: the button reads \"Opening Google…\" and is disabled until Google's page opens.")
def _():
    return auth(join_form(redirecting=True))


@s("google", "Back from Google with an account that has no profile: \"Finish your profile\" with the Google account shown, the name from Google, home church and interests; no email or password.")
def _():
    return auth(join_form(google=True, age_checked=False))


@s("google-invalid", "A blank name on the Google form: the summary and the field explain what to fix.")
def _():
    error = "Enter your name."
    summary = '<div class="auth__alert">' + error_summary("Check your details", [(error, "f-name")]) + "</div>"
    return auth(join_form(google=True, alert=summary, errors={"name": error}, values={"name": ""}))


@s("google-submitting", "Create profile pressed on the Google form: button busy, fields read-only.")
def _():
    return auth(join_form(google=True, busy=True))


@s("google-failed", "Derived: Google did not finish (an error on Google's side, or its answer could not be checked): a message above the form; the email form still works.")
def _():
    return auth(join_form(alert='<div class="auth__alert">' + form_alert(
        "Google sign-up didn't finish", "Nothing was created. Try again, or create your profile with your email below.") + "</div>").replace('tabindex="-1"', 'tabindex="-1" autofocus', 1))


@s("google-limited", "More than 20 Google sign-ins started from one network in 15 minutes (L2-049 AC7, 429 too_many_attempts): a focused message above the form; the email form still works.")
def _():
    return auth(join_form(alert='<div class="auth__alert">' + form_alert(
        "Too many attempts", "Too many attempts. Try again in a few minutes.") + "</div>").replace('tabindex="-1"', 'tabindex="-1" autofocus', 1))


@s("google-unverified", "Back from Google with an email Google has not verified (L2-049 AC3): nothing is created or signed in; a focused message says to verify it with Google or join with email.")
def _():
    return auth(join_form(alert='<div class="auth__alert">' + form_alert(
        "Your Google email isn't verified", "Your Google account's email isn't verified. Verify it with Google, or join with email.") + "</div>").replace('tabindex="-1"', 'tabindex="-1" autofocus', 1))


@s("invalid", "The email already has an account: inline error under Email with a way to sign in.")
def _():
    return auth(join_form(email_error=f'An account with this email already exists. <a class="link" href="{href("sign-in")}">Sign in instead?</a>'))


JOIN_FIELD_ERRORS = {"name": "Enter your name.", "email": "Enter an email address like name@example.com",
                     "password": "Use at least 8 characters"}


@s("invalid-fields", "Fields left empty or malformed: a summary above the form links to each one, and each field says what to fix. Nothing is sent.")
def _():
    summary = '<div class="auth__alert">' + error_summary("Check your details", [
        (JOIN_FIELD_ERRORS["name"], "f-name"), (JOIN_FIELD_ERRORS["email"], "f-email"),
        (JOIN_FIELD_ERRORS["password"], "f-password")]) + "</div>"
    return auth(join_form(alert=summary, errors=JOIN_FIELD_ERRORS,
                          values={"name": "", "email": "grace.thompson@gmail", "password": "abc"}))


@s("age-unconfirmed", "Create profile pressed with \"I'm 16 or older\" unticked (L2-003 AC12): a summary above the form links to the checkbox, which is marked invalid. Nothing is sent and no date of birth is asked.")
def _():
    return auth(join_form(age_error=True))


@s("age-unconfirmed-google", "The same on \"Finish your profile\" after Google (L2-003 AC12): the checkbox is required there too.")
def _():
    return auth(join_form(google=True, age_error=True))


@s("refused", "The server refused the details (a field too long, say): a generic message above the form; everything typed is kept.")
def _():
    return auth(join_form(alert='<div class="auth__alert">' + form_alert(
        "Check your details", "Some of your details weren't accepted. Check each field and try again.") + "</div>"))


@s("limited", "Too many profiles from one network in an hour (L2-034 AC2): a message above the form (focused); everything typed is kept.")
def _():
    return auth(join_form(alert='<div class="auth__alert">' + form_alert(
        "Too many new profiles", "Too many profiles were made from this network in the last hour. Try again later.") + "</div>").replace('tabindex="-1"', 'tabindex="-1" autofocus', 1))


@s("submitting", "Create profile pressed: button busy and disabled, fields read-only, no layout shift.")
def _():
    return auth(join_form(busy=True))


@s("error", "The server did not respond: a message above the form; everything typed is kept.")
def _():
    return auth(join_form(alert='<div class="auth__alert">' + form_alert(
        "We couldn't create your profile", "Our servers didn't respond. Everything you typed is still here, so try again in a moment.") + "</div>"))


# --- Sign in -----------------------------------------------------------------
DELETION_DATE = "May 10, 2026"  # 30 days after the deletion was asked for on Apr 10 (L2-066 AC7)


def signin_card(*, invalid: bool = False, busy: bool = False, locked: bool = False, failed: bool = False,
                suspended: bool = False, redirecting: bool = False, no_account: bool = False, google_failed: bool = False,
                google_suspended: bool = False, google_limited: bool = False, google_unverified: bool = False,
                deleting: bool = False) -> str:
    alert = ""
    if google_limited:
        alert = '<div class="auth__alert">' + form_alert("Too many attempts", "Too many attempts. Try again in a few minutes.") + "</div>"
    if google_unverified:
        alert = '<div class="auth__alert">' + form_alert(
            "Your Google email isn't verified", "Your Google account's email isn't verified. Verify it with Google, or join with email.") + "</div>"
    if invalid:
        # L2-004 AC2: one generic message that names neither field, so no field is marked invalid. The prototype's
        # "That password doesn't match" would reveal that the email has an account; the Google hint is kept instead.
        alert = '<div class="auth__alert">' + form_alert(
            "Email or password is incorrect", "Check both and try again. If you joined with Google, use Continue with Google.") + "</div>"
    if failed:
        alert = '<div class="auth__alert">' + form_alert(
            "We couldn't sign you in", "Something went wrong on our side. Try again in a moment.") + "</div>"
    if google_failed:
        alert = '<div class="auth__alert">' + form_alert(
            "Google sign-in didn't finish", "You're not signed in. Try again, or sign in with your email below.") + "</div>"
    if locked:
        # L2-004 AC3. The button stays enabled: the pause is the server's, per email (ADR 0012).
        alert = '<div class="auth__alert">' + form_alert(
            "Sign-in paused for 15 minutes",
            f'Too many attempts, so we paused sign-in to keep your account safe. <a class="link" href="{href("forgot-password")}">Reset your password</a>') + "</div>"
    if suspended or google_suspended:
        # L2-004 AC4: shown only once the right password was given, or Google vouched for the account (ADR 0012).
        alert = '<div class="auth__alert">' + form_alert(
            "Your account is suspended", "Contact the Christian Fitness team to talk it through.") + "</div>"
    if no_account:
        sso = f"""<div class="sso-notice" role="alert" tabindex="-1" autofocus>
        <p class="sso-notice__account">{google_g("sm")}<span>grace@gracefellowship.ca</span></p>
        <p class="sso-notice__text">There's no Christian Fitness profile on this Google account yet. Create one now — we'll bring over your name and photo.</p>
        <div class="sso-notice__actions">
          <a class="btn btn--primary btn--sm" href="{href("join", "google")}">Create my profile</a>
          <button class="btn btn--ghost btn--sm sso-notice__other" type="button" data-mock-href="{href("google-account-chooser")}">Use another account</button>
        </div>
      </div>"""
    else:
        sso = google_button(loading=redirecting, to=href("google-account-chooser"), disabled=busy)
    submit = (f'<button class="btn btn--neutral btn--lg btn--block auth__submit" type="submit" disabled aria-busy="true">{busy_label("Signing in…")}</button>'
              if busy else '<button class="btn btn--neutral btn--lg btn--block auth__submit" type="submit">Sign in</button>')
    ro = " readonly" if busy else ""
    if deleting:
        # L2-066 AC8: the right credentials (or Google) for an account being deleted give no session; the screen offers Restore,
        # which re-proves them from what was just sent, or leaving the deletion to run.
        body = f"""<div class="sso-notice" role="alert" tabindex="-1" autofocus>
        <p class="sso-notice__title">{icon("alert-circle")}Your account is set to be deleted on {DELETION_DATE}.</p>
        <p class="sso-notice__account">{ME["email"]}</p>
        <p class="sso-notice__text">Restore it to sign in again. Places you held at events went back to other members and aren't restored.</p>
        <div class="sso-notice__actions">
          <a class="btn btn--primary btn--sm" href="{href("home")}">Restore my account</a>
          <a class="btn btn--ghost btn--sm" href="{href("landing")}">Keep it deleted</a>
        </div>
      </div>"""
    else:
        body = f"""<div class="auth__sso">
        {sso}
        {or_divider()}
      </div>
      <form class="auth__fields auth__fields--after-sso" action="{href("home")}" novalidate>
        {field("Email", "email", ME["email"], type_="email", autocomplete="email", readonly=busy)}
        <div class="field">
          <div class="field__label-row">
            <label class="field__label" for="f-password">Password</label>
            <a class="text-link" href="{href("forgot-password")}">Forgot password?</a>
          </div>
          <input class="input" id="f-password" name="password" type="password" value="abundantlife" autocomplete="current-password"{ro}>
        </div>
        {submit}
      </form>"""
    return f"""<div class="signin">
  <header class="signin__header">
    {lockup(href("landing"))}
  </header>
  <main id="main" class="signin__main">
    <div class="signin__card">
      <h1 class="display auth__title">Welcome back</h1>
      <p class="auth__lead">Sign in to see your events, groups and messages.</p>
      {alert}
      {body}
      <p class="auth__alt">New to Christian Fitness? <a href="{href("join")}">Create a profile</a></p>
    </div>
  </main>
</div>"""


def focused(html: str) -> str:
    return html.replace('tabindex="-1"', 'tabindex="-1" autofocus', 1)


s = screen("sign-in", "page", "Sign in", route="/sign-in", group="Public",
           source=SRC + "Member Sign In (8qsq1jzZFMHmGmLigTMojM)",
           not_applicable={"loading": "Static form.", "empty": "A form, not a collection."})


@s("default", "Member sign in: Continue with Google, or email and password, with a reset link and a way to join.")
def _():
    return signin_card()


@s("redirecting", "Continue with Google pressed: the button reads \"Opening Google…\" and is disabled until Google's page opens.")
def _():
    return signin_card(redirecting=True)


@s("google-no-account", "Back from Google with an account that has no profile: the account is named, with \"Create my profile\" and \"Use another account\"; the email form still works.")
def _():
    return signin_card(no_account=True)


@s("google-failed", "Derived: Google did not finish (an error on Google's side, or its answer could not be checked): a message above the form (focused).")
def _():
    return focused(signin_card(google_failed=True))


@s("invalid", "Wrong email or password: one generic message above the form (focused) that names neither field and points Google members to Continue with Google.")
def _():
    return focused(signin_card(invalid=True))


@s("submitting", "Sign in pressed: button busy, fields read-only.")
def _():
    return signin_card(busy=True)


@s("error", "Too many attempts (L2-004 AC3): sign-in paused for 15 minutes, a message above the form (focused) with a reset link to get back in now.")
def _():
    return focused(signin_card(locked=True))


@s("google-limited", "More than 20 Google sign-ins started from one network in 15 minutes (L2-049 AC7, 429 too_many_attempts): a focused message above the form; the email form still works.")
def _():
    return focused(signin_card(google_limited=True))


@s("google-unverified", "Back from Google with an email Google has not verified (L2-049 AC3): nobody is signed in and nothing is created; a focused message says to verify it with Google or join with email.")
def _():
    return focused(signin_card(google_unverified=True))


@s("deleting", "Right credentials, or the Google account, for an account being deleted (L2-066 AC8, 409 account_deleting, no session): a focused notice with the erasure date, Restore my account and Keep it deleted.")
def _():
    return signin_card(deleting=True)


@s("suspended", "A suspended member gave the right password or chose their Google account (L2-004 AC4): a message above the form (focused) to contact the team.")
def _():
    return focused(signin_card(suspended=True))


@s("failed", "The server failed or did not answer: a message above the form; what was typed stays.")
def _():
    return focused(signin_card(failed=True))


# --- Forgot password -----------------------------------------------------------
def forgot(*, invalid: bool = False, busy: bool = False, failed: bool = False, limited: bool = False) -> str:
    alert = ""
    if invalid:
        alert = '<div class="auth__alert">' + error_summary("Check your email address", [("Enter an email address like name@example.com", "f-email")]).replace('tabindex="-1"', 'tabindex="-1" autofocus') + "</div>"
    if failed:
        alert = '<div class="auth__alert">' + form_alert("We couldn't send the email", "Something went wrong on our side. Try again in a minute.") + "</div>"
    if limited:
        alert = '<div class="auth__alert">' + form_alert(
            "Too many requests", "Too many reset links were asked for from this network in the last hour. Try again later.").replace('tabindex="-1"', 'tabindex="-1" autofocus', 1) + "</div>"
    value = "grace.thompson@gmail" if invalid else ME["email"]
    submit = (f'<button class="btn btn--primary btn--lg btn--block auth__submit" type="submit" disabled aria-busy="true">{busy_label("Sending…")}</button>'
              if busy else '<button class="btn btn--primary btn--lg btn--block auth__submit" type="submit">Send reset link</button>')
    return auth(f"""    <form class="auth__form" action="success.html" novalidate>
      <h1 class="display auth__title">Reset your password</h1>
      <p class="auth__lead">Enter the email you joined with and we'll send a link to choose a new one.</p>
      {alert}
      <div class="auth__fields">
        {field("Email", "email", value, type_="email", autocomplete="email", error="Enter an email address like name@example.com" if invalid else "", readonly=busy)}
      </div>
      {submit}
      <p class="auth__alt"><a href="{href("sign-in")}">Back to sign in</a></p>
    </form>""")


s = screen("forgot-password", "page", "Forgot password", route="/forgot-password", group="Public",
           source="Derived from the Join layout.", not_applicable={"loading": "Static form.", "empty": "A form, not a collection."})


@s("default", "Ask for a password reset link by email.")
def _():
    return forgot()


@s("invalid", "The email is incomplete: summary and inline error.")
def _():
    return forgot(invalid=True)


@s("submitting", "Send reset link pressed: busy button.")
def _():
    return forgot(busy=True)


@s("success", "Link sent: says where it went, how long it lasts, and how to resend.")
def _():
    return auth(f"""    <div class="auth__form">
      <h1 class="display auth__title">Check your email</h1>
      <p class="auth__lead">If an account exists for <strong>{ME["email"]}</strong>, a reset link is on its way. It expires in 30 minutes.</p>
      <a class="btn btn--secondary btn--lg btn--block auth__submit" href="{href("sign-in")}">Back to sign in</a>
      <p class="auth__alt">Didn't get it? Check your spam folder or <button class="auth__alt-action" type="button" data-mock-href="submitting.html">send it again</button>.</p>
    </div>""")


@s("error", "Sending failed: message above the form; the email stays filled in.")
def _():
    return forgot(failed=True)


@s("limited", "Too many reset requests from one network in an hour (L2-034 AC3): a message above the form (focused); the email stays filled in.")
def _():
    return forgot(limited=True)


# --- Reset password -----------------------------------------------------------
def reset(*, invalid: bool = False, busy: bool = False, failed: bool = False) -> str:
    alert = ('<div class="auth__alert">' + error_summary("Your passwords don't match", [("Type the same password in both fields", "f-confirm")]).replace('tabindex="-1"', 'tabindex="-1" autofocus') + "</div>") if invalid else ""
    if failed:
        alert = '<div class="auth__alert">' + form_alert("We couldn't save your password", "Something went wrong on our side. Try again in a minute.") + "</div>"
    submit = (f'<button class="btn btn--primary btn--lg btn--block auth__submit" type="submit" disabled aria-busy="true">{busy_label("Saving…")}</button>'
              if busy else '<button class="btn btn--primary btn--lg btn--block auth__submit" type="submit">Save password</button>')
    return auth(f"""    <form class="auth__form" action="success.html" novalidate>
      <h1 class="display auth__title">Choose a new password</h1>
      <p class="auth__lead">For {ME["email"]}.</p>
      {alert}
      <div class="auth__fields">
        {field("New password", "password", "graceandgrit", type_="password", autocomplete="new-password", hint="At least 8 characters", readonly=busy)}
        {field("Confirm new password", "confirm", "graceandgrit" if failed else "graceandgrt", type_="password", autocomplete="new-password", error="Type the same password in both fields" if invalid else "", readonly=busy)}
      </div>
      {submit}
    </form>""")


s = screen("reset-password", "page", "Reset password", route="/reset-password", group="Public",
           source="Derived from the Join layout.", not_applicable={"empty": "A form, not a collection."})


@s("default", "Choose and confirm a new password from the emailed link.")
def _():
    return reset()


@s("loading", "The link is being checked before the form shows (the token has left the address bar).")
def _():
    return auth(f"""    <div class="auth__form" aria-busy="true">
      <h1 class="display auth__title">Choose a new password</h1>
      <p class="auth__lead" role="status">{busy_label("Checking your link…")}</p>
    </div>""")


@s("invalid", "Passwords don't match: summary and inline error on the confirm field.")
def _():
    return reset(invalid=True)


@s("submitting", "Save password pressed: busy button.")
def _():
    return reset(busy=True)


@s("success", "Password saved: one clear next step.")
def _():
    return auth(f"""    <div class="auth__form">
      <h1 class="display auth__title">Password saved</h1>
      <p class="auth__lead">You can sign in with your new password now. We've signed you out on your other devices.</p>
      <a class="btn btn--primary btn--lg btn--block auth__submit" href="{href("sign-in")}">Sign in</a>
    </div>""")


@s("failed", "Saving failed: message above the form; both passwords stay filled in.")
def _():
    return reset(failed=True)


@s("unchecked", "Checking the link failed: says so and offers to try again.")
def _():
    return auth(f"""    <div class="auth__form">
      <h1 class="display auth__title">We couldn't check your link</h1>
      <p class="auth__lead">Something went wrong on our side. Try again in a minute.</p>
      <button class="btn btn--primary btn--lg btn--block auth__submit" type="button" data-mock-href="loading.html">Try again</button>
      <p class="auth__alt"><a href="{href("sign-in")}">Back to sign in</a></p>
    </div>""")


@s("error", "The link has expired, was used or is unknown: explains and offers a new one.")
def _():
    return auth(f"""    <div class="auth__form">
      <h1 class="display auth__title">This link has expired</h1>
      <p class="auth__lead">Reset links last 30 minutes, and each one works once. Ask for a new one and use it right away.</p>
      <a class="btn btn--primary btn--lg btn--block auth__submit" href="{href("forgot-password")}">Send a new link</a>
      <p class="auth__alt"><a href="{href("sign-in")}">Back to sign in</a></p>
    </div>""")


# ===========================================================================
# Home
# ===========================================================================
def home_rows(events) -> str:
    out = []
    for e in events:
        end = ('<span class="event-row__end event-row__end--going">Going</span>' if e["registered"]
               else f'<span class="event-row__end">{e["price"] or SEE_ORGANIZER}</span>')
        out.append(f"""<li><a class="event-row" href="{ev_link(e)}">
              <div class="event-row__date"><p class="event-row__month">{e["month"]}</p><p class="event-row__day">{e["day"]}</p></div>
              <div class="event-row__body"><p class="event-row__title">{e["title"]}</p><p class="event-row__meta">{e["weekday"]} {e["time"]} · {e["area"]}</p></div>
              {end}
            </a></li>""")
    return f'<ul class="list-ruled mt-3">{"".join(out)}</ul>'


def mini_conversations(convs) -> str:
    items = []
    for c in convs:
        unread = c["unread"] > 0
        dot = f'<span class="unread-dot" role="img" aria-label="{c["unread"]} unread"></span>' if unread else ""
        items.append(f"""<li><a class="mini-row" href="{conv_link(c)}">
                {avatar(c["initials"], group=c.get("group", False))}
                <div class="mini-row__body">
                  <p class="mini-row__top"><span class="mini-row__name{' mini-row__name--unread' if unread else ''}">{c["name"]}</span><span class="mini-row__time">{c["time"]}</span></p>
                  <p class="mini-row__text{' mini-row__text--unread' if unread else ''}">{c["last"]}</p>
                </div>{dot}
              </a></li>""")
    return f'<ul class="mini-list">{"".join(items)}</ul>'


def mini_pros() -> str:
    items = "".join(f"""<li><a class="mini-row" href="{svc_link(sv)}">
                {service_avatar(sv)}
                <div class="mini-row__body"><p class="mini-row__name">{sv["name"]}</p><p class="mini-row__text">{sv["role"]} · {sv["where"]}</p></div>
              </a></li>""" for sv in SERVICES[:3])
    return f'<ul class="mini-list">{items}</ul>'


def next_event_card() -> str:
    e = EV["sunrise-5k"]
    return f"""<article class="next-event" aria-labelledby="next-title">
            <a class="next-event__media" href="{href("event-detail")}" aria-label="{e["title"]} details">
              {image(e["image"], "next-event__image")}
              <span class="next-event__pill">You're going · in 3 days</span>
            </a>
            <div class="next-event__body">
              <div class="next-event__info">
                <p class="next-event__when">{e["weekday"]}, {e["month"]} {e["day"]} · {e["time"]}</p>
                <h2 class="display next-event__title" id="next-title">{e["title"]}</h2>
                <p class="place">{icon("map-pin")}<span>{e["place"]}</span></p>
              </div>
              <div class="btn-row">
                <a class="btn btn--secondary btn--sm" href="{href("messages")}">{icon("message-circle")}Group chat</a>
                <a class="btn btn--primary btn--sm" href="{href("event-detail")}">Details</a>
              </div>
            </div>
          </article>"""


def home(*, greeting: str = "Good morning, Grace", next_card: str | None = None, rows: str | None = None,
         messages: str | None = None, pros: str | None = None) -> str:
    rest = [e for e in MEMBER_EVENTS if e["id"] != "sunrise-5k"]
    return f"""    <div class="container page">
      <h1 class="display page-title--greeting">{greeting}</h1>
      <div class="split split--home">
        <div>
          {next_card if next_card is not None else next_event_card()}
          <div class="section-head mt-section">
            <h2 class="display section-title">Coming up</h2>
            <a class="text-link" href="{href("events")}">All events {icon("arrow-right")}</a>
          </div>
          {rows if rows is not None else home_rows(rest)}
        </div>
        <aside class="aside-stack" aria-label="Messages and professionals">
          <section aria-labelledby="home-messages">
            <div class="section-head">
              <h2 class="display section-title" id="home-messages">Messages</h2>
              <a class="text-link" href="{href("messages")}">Open</a>
            </div>
            {messages if messages is not None else mini_conversations(CONVERSATIONS[:3])}
          </section>
          <section class="divided-section" aria-labelledby="home-pros">
            <div class="section-head">
              <h2 class="display section-title" id="home-pros">New professionals</h2>
              <a class="text-link" href="{href("services")}">Browse</a>
            </div>
            {pros if pros is not None else mini_pros()}
          </section>
        </aside>
      </div>
    </div>"""


def sk_rows(n: int, *, end: bool = True) -> str:
    row = ('<li class="event-row"><span class="skeleton skeleton--date"></span><div class="event-row__body skeleton-stack">'
           '<span class="skeleton skeleton--text w-55"></span><span class="skeleton skeleton--text-sm w-40"></span></div>'
           + ('<span class="skeleton skeleton--text-sm"></span>' if end else "") + '</li>')
    return f'<ul class="list-ruled mt-3">{row * n}</ul>'


def sk_mini(n: int, square: bool = False) -> str:
    row = (f'<li class="mini-row"><span class="skeleton skeleton--avatar{" skeleton--square" if square else ""}"></span>'
           '<div class="mini-row__body skeleton-stack"><span class="skeleton skeleton--text w-55"></span><span class="skeleton skeleton--text-sm w-90"></span></div></li>')
    return f'<ul class="mini-list">{row * n}</ul>'


s = screen("home", "page", "Home", route="/home", source=SRC + "Home (crjWXYxkk9Vzfuqk7tYafn)")


@s("default", "Signed-in home: Grace's next event, more coming up, recent messages and new professionals.")
def _():
    return member_shell("home", home())


@s("loading", "Home while it loads: the greeting is known; every section shows layout-matching skeletons.")
def _():
    card = ('<div class="next-event"><span class="skeleton skeleton--block skeleton--image-16x8"></span>'
            '<div class="next-event__body"><div class="next-event__info skeleton-stack u-grow">'
            '<span class="skeleton skeleton--text-sm w-40"></span><span class="skeleton skeleton--title-lg"></span>'
            '<span class="skeleton skeleton--text w-55"></span></div><div class="btn-row"><span class="skeleton skeleton--button"></span>'
            '<span class="skeleton skeleton--button skeleton--button-sm"></span></div></div></div>')
    content = home(next_card=card, rows=sk_rows(3), messages=sk_mini(3, True), pros=sk_mini(3))
    return member_shell("home", loading_region("Loading your home page", content))


@s("empty", "A new member with no registrations or messages yet: each personal section says what to do next.")
def _():
    card = f"""<div class="empty-card">
            <h2 class="display empty-card__title">No events yet</h2>
            <p class="empty-card__text">Find a run, workout or gathering near you. Your next one will show here, with its group chat one tap away.</p>
            <div class="empty-card__actions"><a class="btn btn--primary btn--sm" href="{href("events")}">Browse events</a></div>
          </div>"""
    rows = home_rows([dict(e, registered=False) for e in EVENTS[:3]])
    msgs = '<div class="empty-inline"><p class="empty-inline__text">No messages yet. Register for an event and you\'ll join its group chat.</p></div>'
    return member_shell("home", home(greeting="Welcome, Grace", next_card=card, rows=rows, messages=msgs), unread=0)


@s("error", "Home failed to load: the shell and greeting stay; a retry and a way to the events list.")
def _():
    content = f"""    <div class="container page">
      <h1 class="display page-title--greeting">Good morning, Grace</h1>
      {error_block("Your home page didn't load", "We couldn't reach Christian Fitness. Check your connection and try again.", retry="default.html", back=("Browse events", href("events")), ref="CF-H7Q2")}
    </div>"""
    return member_shell("home", content, unread=0)


@s("partial", "Messages failed to load while everything else worked: the section offers a retry in place.")
def _():
    msgs = f"""<div class="inline-error" role="alert">{icon("alert-circle")}<div class="inline-error__body">
              <p class="inline-error__title">Messages didn't load.</p><p>Your events are up to date.</p>
              <button type="button" data-mock-href="default.html">Try again</button></div></div>"""
    return member_shell("home", home(messages=msgs), unread=0)


@s("external", "Coming up includes events run by other organizers: each ends with the organizer's price, or \"See organizer for price\", never \"Free\".")
def _():
    return member_shell("home", home(rows=home_rows([EV["park-bootcamp"], EXTERNAL_EVENT, EXTERNAL_LONG])))


@s("offline", "No connection: home stays on screen with an offline banner until reconnected.")
def _():
    b = banner("warning", "wifi-off", "<strong>You're offline.</strong> Pages you've opened stay on screen. Check your connection to load new updates.", dismiss=False)
    return member_shell("home", home(), banner=b)


# ===========================================================================
# Events
# ===========================================================================
def chip_bar(active: str, going: bool, links: dict | None = None, *, series: bool = False) -> str:
    links = links or {}
    chips = "".join(
        f'<a class="chip" href="{links.get(c, "#")}"{CUR if c == active else ""}>{c}</a>'
        if links else f'<button class="chip" type="button" aria-pressed="{"true" if c == active else "false"}">{c}</button>'
        for c in EVENT_CATEGORIES)
    only = "Only series I've joined" if series else "Only events I'm going to"
    return f"""<div class="chip-bar chip-bar--tight" role="group" aria-label="Filter {'series' if series else 'events'}">
          {chips}
          <span class="chip-bar__divider" aria-hidden="true"></span>
          <label class="check"><input class="check__box" type="checkbox"{" checked" if going else ""}> {only}</label>
        </div>"""


CAT_LINKS = {"All": href("events"), "Run": href("events", "filtered"), "Workshop": href("events", "no-results"),
             "Workout": href("events", "filtered"), "Basketball": href("events", "filtered"), "Mobility": href("events", "filtered"),
             "Retreat": href("events", "no-results")}
SERIES_CAT_LINKS = {"All": href("events", "series"), "Mobility": href("events", "series-empty"),
                    "Workshop": href("events", "series-empty"), "Retreat": href("events", "series-empty")}


def session_line(e: dict) -> str:
    """"Session 3 of 8 · Every Tuesday" for a date that belongs to a series; nothing for a one-off."""
    if not e.get("series"):
        return ""
    sr = SR[e["series"]]
    return f'Session {e["session"]} of {len(sr["sessions"])} · {sr["cadence"]}'


def part_of_line(e: dict) -> str:
    """"Part of Couch to 5K Run Club": the Events list shows only a series' next session (ADR 0080)."""
    return f'Part of {SR[e["series"]]["title"]}'


def going_foot(e: dict, left_html: str) -> str:
    return f'<div class="event-card__foot"><span class="event-card__going">{e["going"]} going{left_html}</span><span class="event-card__price">{e["price"]}</span></div>'


def card_link(e: dict) -> str:
    if not e.get("external"):
        return ev_link(e)
    return href("event-detail", "external" if e["id"] == "lakeside-10k" else "external-no-price")


def external_card_foot(e: dict) -> str:
    """Another organizer's event: no going count or spots; the price in the organizer's words."""
    return ('<div class="event-card__foot"><span class="event-card__organizer">Another organizer</span>'
            f'<span class="event-card__price">{e["price"] or SEE_ORGANIZER}</span></div>')


def event_card(e: dict) -> str:
    external = bool(e.get("external"))
    left = 99 if external else e["capacity"] - e["going"]
    left_html = f'<span class="event-card__left"> · {left} spots left</span>' if left <= 10 else ""
    going = '<span class="going-pill">Going</span>' if e["registered"] else ""
    series = (f'<p class="event-card__series">{icon("repeat", "icon--xs")}<span>{part_of_line(e)} · {session_line(e)}</span></p>'
              if e.get("series") else "")
    return f"""<li><a class="event-card" href="{card_link(e)}">
            <div class="event-card__media">
              {image(e["image"], "event-card__image")}
              <div class="date-badge" aria-hidden="true"><span class="date-badge__month">{e["month"]}</span><span class="date-badge__day">{e["day"]}</span></div>
              {going}
            </div>
            <div class="event-card__body">
              <p class="event-card__meta">{e["category"]} · <span class="visually-hidden">{e["month"]} {e["day"]}, </span>{e["weekday"]} {e["time"]}</p>
              {series}
              <h2 class="display event-card__title">{e["title"]}</h2>
              <p class="place place--sm">{icon("map-pin")}<span>{e["place"]}</span></p>
              <div class="event-card__spacer"></div>
              {external_card_foot(e) if external else going_foot(e, left_html)}
            </div>
          </a></li>"""


def session_meter(sr: dict, *, mine: bool = False) -> str:
    """One bar per session. The text beside or above it carries the numbers; the bars are decoration."""
    def mod(x):
        if x["status"] == "cancelled":
            return " session-meter__bar--cancelled"
        if x["status"] == "next":
            return " session-meter__bar--next"
        done = x["attended"] is True if mine else x["status"] == "past"
        return " session-meter__bar--done" if done else ""
    return ('<span class="session-meter" aria-hidden="true">'
            + "".join(f'<span class="session-meter__bar{mod(x)}"></span>' for x in sr["sessions"]) + '</span>')


def series_link(sr: dict) -> str:
    return href("event-series", {"couch-to-5k": "default", "park-bootcamp": "not-joined"}.get(sr["id"], "not-joined"))


def series_row(sr: dict) -> str:
    nxt = next((x for x in sr["sessions"] if x["status"] == "next"), None)
    live = [x for x in sr["sessions"] if x["status"] != "cancelled"]
    done = sum(1 for x in sr["sessions"] if x["status"] == "past")
    end = '<span class="tag tag--sm">Joined</span>' if sr["joined"] else f'<span class="series-row__price">{sr["series_price"]}</span>'
    nxt_html = f'<span class="series-row__next">Next {nxt["month"]} {nxt["day"]} {icon("arrow-right", "icon--xs")}</span>' if nxt else ""
    return f"""<li><a class="series-row" href="{series_link(sr)}">
            {image(sr["image"], "series-row__image")}
            <div class="series-row__body">
              <p class="series-row__meta">{icon("repeat", "icon--xs")}{sr["cadence"]} · {sr["time"]}</p>
              <h2 class="display series-row__title">{sr["title"]}</h2>
              <p class="series-row__sub">{LS[sr["host"]]["name"]} · {sr["area"]} · {sr["range"]}</p>
              {session_meter(sr)}
              <p class="visually-hidden">{done} of {len(live)} sessions done</p>
            </div>
            <div class="series-row__end">{end}{nxt_html}</div>
          </a></li>"""


def events_page(body: str, *, active: str = "All", going: bool = False, search: str = "", view: str = "dates") -> str:
    value = f' value="{search}"' if search else ""
    series = view == "series"
    views = (f'<a class="segmented__option" href="{href("events")}"{"" if series else CUR}>By date</a>'
             f'<a class="segmented__option" href="{href("events", "series")}"{CUR if series else ""}>{icon("repeat")}Series ({len(SERIES)})</a>')
    return f"""    <div class="container page">
      <div class="page-head">
        <div>
          <h1 class="display page-title">Events</h1>
          <p class="subtitle">From the churches, clubs and coaches in our directory. Free unless marked.</p>
        </div>
        <form class="search" role="search">
          <label class="visually-hidden" for="event-search">Search events</label>
          {icon("search", "search__icon")}
          <input class="search__input" id="event-search" type="search" placeholder="Search events"{value}>
        </form>
      </div>
      <nav class="segmented" aria-label="View">{views}</nav>
      {chip_bar(active, going, dict(SERIES_CAT_LINKS if series else CAT_LINKS), series=series)}
{body}
    </div>"""


def grid(evts) -> str:
    return f'<ul class="event-grid">{"".join(event_card(e) for e in evts)}</ul>'


def series_list(items) -> str:
    return f'<ul class="card card--list series-list">{"".join(series_row(x) for x in items)}</ul>'


s = screen("events", "page", "Events", route="/events", source=SRC + "Events (uawpB3NVofSGDh6DhtRnY1)")


@s("default", "By date: all upcoming events as cards with date, category, place, how many are going and price; a date that belongs to a series says which session it is.")
def _():
    return member_shell("events", events_page(grid(MEMBER_EVENTS)))


@s("series", "Series view: the three series as rows with cadence, host, dates, progress through the sessions, Joined or the price, and the next date.")
def _():
    return member_shell("events", events_page(series_list(SERIES), view="series"))


@s("series-joined", "Series view with \"Only series I've joined\" ticked: Couch to 5K Run Club.")
def _():
    return member_shell("events", events_page(series_list([x for x in SERIES if x["joined"]]), view="series", going=True))


@s("series-empty", "Series view, Mobility filter with no series: \"No series here yet\" and a way back to all series.")
def _():
    return member_shell("events", events_page(empty_block(
        "No series here yet", "Series are weekly or monthly programs you can join once and come to every time.",
        f'<a class="btn btn--primary btn--sm" href="{href("events", "series")}">Show all series</a>', tag="p"),
        active="Mobility", view="series"))


@s("series-search-no-results", "Series view with a search that matches no series titles.")
def _():
    return member_shell("events", events_page(empty_block(
        "No series here yet", "Series are weekly or monthly programs you can join once and come to every time.",
        f'<a class="btn btn--primary btn--sm" href="{href("events", "series")}">Show all series</a>', tag="p"),
        search="yoga", view="series")).replace("\n  \n", "\n\n")


@s("series-loading", "Series view loading: three row skeletons.")
def _():
    row = ('<li class="series-row"><span class="skeleton skeleton--block skeleton--image-16x9"></span><div class="series-row__body skeleton-stack">'
           '<span class="skeleton skeleton--text-sm w-40"></span><span class="skeleton skeleton--title"></span>'
           '<span class="skeleton skeleton--text-sm w-80"></span></div></li>')
    return member_shell("events", events_page(loading_region("Loading series", f'<ul class="card card--list series-list">{row * 3}</ul>'), view="series"))


@s("series-error", "Series failed to load: the view switch and filters stay; retry in place.")
def _():
    return member_shell("events", events_page(error_block(
        "Series didn't load", "We couldn't reach Christian Fitness. Check your connection and try again.", retry="series.html", ref="CF-S2R8"),
        view="series"))


@s("loading", "Events loading: four card skeletons in the same grid.")
def _():
    card = ('<li><div class="event-card"><span class="skeleton skeleton--block skeleton--image-16x9"></span><div class="event-card__body skeleton-stack">'
            '<span class="skeleton skeleton--text-sm w-40"></span><span class="skeleton skeleton--title"></span><span class="skeleton skeleton--text w-55"></span>'
            '<div class="event-card__spacer"></div><span class="skeleton skeleton--text-sm w-80"></span></div></div></li>')
    return member_shell("events", events_page(loading_region("Loading events", f'<ul class="event-grid">{card * 4}</ul>')))


@s("empty", "No events posted at all yet: explains the weekly rhythm and points home.")
def _():
    return member_shell("events", events_page(empty_block(
        "No events yet", "The churches, clubs and coaches in our directory post runs, workouts and gatherings every week. They'll show up here as soon as they're live.",
        f'<a class="btn btn--primary btn--sm" href="{href("home")}">Back to home</a>')))


@s("error", "Events failed to load: filters stay; retry in place.")
def _():
    return member_shell("events", events_page(error_block(
        "Events didn't load", "We couldn't reach Christian Fitness. Check your connection and try again.", retry="default.html", ref="CF-E3K9")))


@s("external", "Events run by other organizers sit in the grid with ours: \"Another organizer\" in place of the going count, and their price in their words or \"See organizer for price\"; no spots, no \"Free\".")
def _():
    return member_shell("events", events_page(grid([EV["sunrise-5k"], EXTERNAL_EVENT, EXTERNAL_LONG])))


@s("loading-more", "The end of the list reached: the next 20 are on their way, a spinner under the cards.")
def _():
    more = ('<div class="feed-end"><span class="spinner" role="status"><span class="spinner__ring" aria-hidden="true"></span>'
            '<span>Loading more events…</span></span></div>')
    return member_shell("events", events_page(grid(MEMBER_EVENTS) + more))


@s("more-error", "The next 20 did not load: the cards stay, with Try again under them.")
def _():
    more = ('<div class="feed-end"><div class="inline-error" role="alert">' + icon("alert-circle") +
            '<div class="inline-error__body"><p class="inline-error__title">More events didn\'t load.</p>'
            '<p>The ones above are still here.</p><button class="inline-error__retry" type="button">Try again</button></div></div></div>')
    return member_shell("events", events_page(grid(MEMBER_EVENTS) + more))


@s("capped", "200 events shown: the list stops with a note, since more would slow the page.")
def _():
    note = '<div class="feed-end"><p>Showing the next 200 events. Choose a category to see others.</p></div>'
    return member_shell("events", events_page(grid(MEMBER_EVENTS) + note))


@s("no-results", "Workshop filter with nothing posted: the prototype's \"Nothing here yet\" state, filters still visible.")
def _():
    return member_shell("events", events_page(empty_block(
        "Nothing here yet", "No workshop events right now. New ones are posted every week.",
        '<a class="btn btn--primary btn--sm" href="default.html">Show all events</a>', tag="p"), active="Workshop"))


@s("search-no-results", "A search for yoga has no matching event titles.")
def _():
    return member_shell("events", events_page(empty_block(
        "No events match your search", "Try another search or clear the search and filters.",
        '<a class="btn btn--primary btn--sm" href="default.html">Clear search and filters</a>', tag="p"), search="yoga")).replace("\n  \n", "\n\n")


@s("filtered", "Run filter: the Easter Sunrise 5K and Couch to 5K: Week 3.")
def _():
    return member_shell("events", events_page(grid([e for e in MEMBER_EVENTS if e["category"] == "Run"]), active="Run"))


@s("going", "\"Only events I'm going to\" ticked: Grace's three registrations.")
def _():
    return member_shell("events", events_page(grid([e for e in MEMBER_EVENTS if e["registered"]]), going=True))


@s("going-empty", "The member has no matching registered events.")
def _():
    return member_shell("events", events_page(empty_block(
        "No events you’re going to", "You have no upcoming registrations matching these filters.",
        '<a class="btn btn--primary btn--sm" href="default.html">Clear search and filters</a>', tag="p"), going=True)).replace("\n  \n", "\n\n")


# ===========================================================================
# Event detail
# ===========================================================================
def host_card(host_id: str, *, kind: bool = True) -> str:
    h = LS[host_id]
    link = href("listing-profile", {"lakeshore-runners": "default", "okafor": "person", "cf-team": "one-off",
                                    "northline": "unverified"}.get(host_id, "default"))
    return f"""<a class="host-card" href="{link}">
              {listing_mark(h)}
              <span class="host-card__body">
                <span class="host-card__label">Hosted by{f' · {h["kind"]}' if kind else ''}</span>
                <span class="host-card__name"><span>{h["name"]}</span>{verified_badge() if h["verified"] else ''}</span>
              </span>
              {icon("arrow-right", "host-card__arrow")}
            </a>"""


def series_card(e: dict) -> str:
    """On a date that belongs to a series: which session it is, the series, and the next dates after it."""
    if not e.get("series"):
        return ""
    sr = SR[e["series"]]
    later = [x for x in sr["sessions"] if x["n"] > e["session"] and x["status"] in ("upcoming", "cancelled")][:3]
    tiles = "".join(
        (f'<li class="series-card__date series-card__date--cancelled"><p class="series-card__when">{x["weekday"]} {x["month"]} {x["day"]} · Cancelled</p>'
         if x["status"] == "cancelled" else
         f'<li class="series-card__date"><p class="series-card__when">{x["weekday"]} {x["month"]} {x["day"]}</p>')
        + f'<p class="series-card__topic">{x["topic"]}</p></li>' for x in later)
    return f"""<section class="series-card" aria-labelledby="series-card-title">
            <div class="series-card__head">
              <div>
                <p class="series-card__meta">{icon("repeat")}{session_line(e)}</p>
                <h2 class="display series-card__title" id="series-card-title">{sr["title"]}</h2>
              </div>
              <a class="btn btn--secondary btn--sm series-card__action" href="{series_link(sr)}">{'View series' if sr["joined"] else 'Join the series'} {icon("arrow-right")}</a>
            </div>
            {f'<ul class="series-card__dates">{tiles}</ul>' if tiles else ''}
          </section>"""


def register_panel(e: dict, mode: str) -> str:
    """mode: registered | reserved | open | failed | full | registering"""
    full = mode == "full"
    spots = f'{e["capacity"] - e["going"]} of {e["capacity"]} spots left'
    after = f"""<div class="btn-grid mt-3">
                  <button class="btn btn--secondary btn--sm" type="button" data-mock-href="{href("toast", "info")}">{icon("calendar-plus")}Calendar</button>
                  <a class="btn btn--secondary btn--sm" href="{href("messages")}">{icon("message-circle")}Group chat</a>
                </div>
                <button class="btn btn--quiet mt-3" type="button" data-mock-href="{href("cancel-registration")}">Can't make it</button>"""
    if mode == "registered":
        action = f"""<div class="register__state">
                <p class="register__confirmed" role="status">{icon("check", "icon--lg")}You're going</p>
                {after}
              </div>"""
    elif mode == "reserved":
        # A paid event: there is no online payment yet, so the spot is held and paid for in person.
        action = f"""<div class="register__state">
                <p class="register__confirmed" role="status">{icon("check", "icon--lg")}You're going</p>
                <p class="register__note">Your spot is reserved. Pay the host at the event; online payment is not available yet.</p>
                {after}
              </div>"""
    elif full:
        # No waitlist (L2-011 AC3): the button is replaced, not disabled.
        action = """<div class="register__state">
                <p class="register__full" role="status">This event is full</p>
              </div>"""
    else:
        label = busy_label("Registering…") if mode == "registering" else "Register"
        busy = ' disabled aria-busy="true"' if mode == "registering" else ""
        error = ('<p class="register__error" role="alert">We couldn\'t register you. Try again in a moment.</p>'
                 if mode == "failed" else "")
        action = f"""<div class="register__state">
                {error}<button class="btn btn--primary btn--lg btn--block" type="button"{busy} data-mock-href="{href("toast", "success")}">{label}</button>
                <p class="register__note">You'll be added to the event's group chat.</p>
              </div>"""
    going = e["going"]
    stack = "".join(avatar(i, size="sm") for i in ["MC", "DO", "PN", "AK", "JR"])
    return f"""<aside class="sticky-aside" aria-label="Registration">
            <div class="card card--pad-sm">
              <div class="register__head"><p class="register__price">{e["price"]}</p><p class="register__spots">{spots}</p></div>
              {action}
              <div class="register__going">
                <p class="register__count">{going} going</p>
                <div class="avatar-stack">{stack}<span class="avatar-stack__label">Michael, Danielle and {going - 2} others</span></div>
              </div>
            </div>
            {host_card(e["host"])}
          </aside>"""


ABOUT_MORE = '<p class="prose--muted">All paces welcome. Our volunteers will be wearing Bordeaux shirts at the meeting point. If you need to cancel, please do so 24 hours ahead so someone on the waitlist can take your place.</p>'


def outside_link(host: str, label: str) -> str:
    """A text link that leaves the app: a new tab, no access back, and it says so."""
    return (f'<a class="text-link" href="https://{host}/" target="_blank" rel="noopener noreferrer">{label}'
            f'{icon("external-link", "link__external")}<span class="visually-hidden"> (opens in a new tab)</span></a>')


def source_note(host: str, *, text: str = "", correction: str = "", hint: str = "") -> str:
    """The design system's source note: what the page is, where its facts came from and how to correct it."""
    lead = f'<p class="source-note__text">{text}</p>' if text else ""
    fix = f'<a class="text-link" href="{correction}">Ask for a correction or removal</a>' if correction else ""
    tip = f'<p class="source-note__hint">{hint}</p>' if hint else ""
    return f'<div class="source-note">{lead}<p class="source-note__links">{outside_link(host, "Source: " + host)}{fix}</p>{tip}</div>'


def organizer_panel(e: dict) -> str:
    """Another organizer's event: their price, who runs it, their sign-up link and the source."""
    x = e["external"]
    words = "" if e["price"] else " register__price--words"
    return f"""<aside class="sticky-aside" aria-label="Sign up">
            <div class="card card--pad-sm">
              <p class="register__price{words}">{e["price"] or SEE_ORGANIZER}</p>
              <p class="register__organizer">Organized by {LS[e["host"]]["name"]}. Christian Fitness doesn't run this event: sign up, pay and check the details with them.</p>
              <div class="register__state">
                <a class="btn btn--primary btn--lg btn--block" href="https://{x["signup_host"]}/" target="_blank" rel="noopener noreferrer">Sign up with the organizer{icon("external-link")}<span class="visually-hidden"> on {x["signup_host"]} (opens in a new tab)</span></a>
                <p class="register__note" aria-hidden="true">Goes to {x["signup_host"]} in a new tab</p>
              </div>
              {source_note(x["source_host"])}
            </div>
            {host_card(e["host"])}
          </aside>"""


def detail(e: dict, mode: str) -> str:
    schedule = ""
    if e["id"] == "sunrise-5k":
        items = "".join(f'<li><span class="schedule__time">{t}</span><span class="schedule__what">{w}</span></li>' for t, w in SCHEDULE)
        schedule = f"""<section class="block-section" aria-labelledby="schedule-title">
              <h2 class="display section-title" id="schedule-title">Schedule</h2>
              <ol class="schedule">{items}</ol>
            </section>"""
    return f"""    <div class="container page--detail">
      <a class="back-link" href="{href("events")}">{icon("arrow-left")} All events</a>
      {image(e["image"], "banner-image")}
      <div class="split split--detail">
        <div>
          <p class="eyebrow">{e["category"]}</p>
          <h1 class="display detail-title">{e["title"]}</h1>
          <dl class="facts">
            <div class="facts__item">{icon("clock", "facts__icon")}<div><dt>{e["weekday"]}, {e["month"]} {e["day"]}</dt><dd>{e["time"]} · about 90 minutes</dd></div></div>
            <div class="facts__item">{icon("map-pin", "facts__icon")}<div><dt>{e["place"]}</dt><dd>{e["area"]}, Toronto</dd></div></div>
          </dl>
          {series_card(e)}
          <section class="block-section" aria-labelledby="about-title">
            <h2 class="display section-title" id="about-title">About</h2>
            <p class="prose lead">{e["summary"]}</p>
            {"" if mode == "external" else ABOUT_MORE}
          </section>
          {schedule}
        </div>
        {organizer_panel(e) if mode == "external" else register_panel(e, mode)}
      </div>
    </div>"""


s = screen("event-detail", "page", "Event detail", route="/events/:id", source=SRC + "Event Detail (bMot5Cj5p1yCN4wNfWDvdc)",
           not_applicable={"empty": "One event, not a collection; a missing event is the not-found page."})


@s("default", "Easter Sunrise 5K, a one-off Grace is registered for: confirmation, calendar, group chat, \"Can't make it\", and who hosts it.")
def _():
    return member_shell("events", detail(EV["sunrise-5k"], "registered"))


@s("session", "Couch to 5K: Week 3, one date of a series Grace has joined: the series card names the session, links to the series and shows the next three dates.")
def _():
    return member_shell("events", detail(EV["c25k-week-3"], "registered"))


@s("unregistered", "Saturday Park Bootcamp, not registered yet: one primary Register button; the series card offers \"Join the series\".")
def _():
    return member_shell("events", detail(EV["park-bootcamp"], "open"))


@s("registering", "Register pressed: button busy until the spot is confirmed.")
def _():
    return member_shell("events", detail(EV["park-bootcamp"], "registering") + note(
        "The panel swaps to \"You're going\" with a 180 ms fade and 4 px rise (none under reduced motion), then the success toast appears.",
        "top: 30rem; right: 1rem;"))


@s("reserved", "A paid event, registered: the spot is reserved and the panel says how to pay.")
def _():
    return member_shell("events", detail(dict(EV["park-bootcamp"], going=39, registered=True), "reserved"))


@s("failed", "Register pressed but the request failed: a generic message above the Register button, which stays usable.")
def _():
    return member_shell("events", detail(EV["park-bootcamp"], "failed"))


@s("full", "Saturday Park Bootcamp at capacity (50 of 50): \"This event is full\" in place of the Register button; no waitlist.")
def _():
    return member_shell("events", detail(dict(EV["park-bootcamp"], going=50), "full"))


@s("external", "Another organizer's event: their price in their words, who runs it, \"Sign up with the organizer\" and the source, each saying it opens in a new tab. No Register, spots, attendees or group chat.")
def _():
    return member_shell("events", detail(EXTERNAL_EVENT, "external"))


@s("external-no-price", "Another organizer's event with no price, long organizer and host names (they wrap) and no picture of its own (its category's photo): \"See organizer for price\".")
def _():
    return member_shell("events", detail(EXTERNAL_LONG, "external"))


@s("loading", "Event detail loading: banner, title, facts and registration panel as skeletons.")
def _():
    body = f"""    <div class="container page--detail">
      <a class="back-link" href="{href("events")}">{icon("arrow-left")} All events</a>
      <span class="skeleton skeleton--image-banner"></span>
      <div class="split split--detail">
        <div class="skeleton-stack">
          <span class="skeleton skeleton--text-sm w-20"></span>
          <h1 class="visually-hidden">Loading event</h1>
          <span class="skeleton skeleton--title-lg"></span>
          <span class="skeleton skeleton--title w-40"></span>
          <div class="facts"><span class="skeleton skeleton--text w-80"></span><span class="skeleton skeleton--text w-80"></span></div>
          <div class="block-section skeleton-stack"><span class="skeleton skeleton--text w-90"></span><span class="skeleton skeleton--text w-80"></span><span class="skeleton skeleton--text w-55"></span></div>
        </div>
        <div class="card card--pad-sm skeleton-stack sticky-aside"><span class="skeleton skeleton--title w-30"></span><span class="skeleton skeleton--button-block"></span><span class="skeleton skeleton--text-sm w-80"></span></div>
      </div>
    </div>"""
    return member_shell("events", loading_region("Loading event", body))


@s("error", "Event failed to load: back link stays; retry or return to all events.")
def _():
    body = f"""    <div class="container page--detail">
      <a class="back-link" href="{href("events")}">{icon("arrow-left")} All events</a>
      <h1 class="visually-hidden">Event</h1>
      {error_block("This event didn't load", "We couldn't reach Christian Fitness. Your registration, if you have one, is safe.", retry="default.html", back=("All events", href("events")), ref="CF-D4M1")}
    </div>"""
    return member_shell("events", body)


# ===========================================================================
# Services
# ===========================================================================
def svc_chips(active: str) -> str:
    links = {"All": href("services"), "Nutrition": href("services", "filtered")}
    chips = "".join(f'<a class="chip" href="{links.get(c, href("services", "filtered"))}"{CUR if c == active else ""}>{c}</a>'
                    for c in SERVICE_CATEGORIES)
    return f'<div class="chip-bar" role="group" aria-label="Filter professionals">{chips}</div>'


def svc_list(items, current: str) -> str:
    rows = "".join(f"""<li><a class="service-row" href="{svc_link(sv)}"{' aria-current="true"' if sv["id"] == current else ''}>
              {service_avatar(sv, "xl")}
              <div class="mini-row__body"><p class="mini-row__name">{sv["name"]}</p><p class="mini-row__text">{sv["role"]} · {sv["where"]}</p></div>
              <span class="service-row__price">{sv["price"]}</span>
            </a></li>""" for sv in items)
    return f'<ul class="card card--list" aria-label="Professionals">{rows}</ul>'


def sourced_detail(sv: dict) -> str:
    """A professional listed from their public page: no account, so no booking or message; their own website only."""
    note_html = source_note(
        sv["source_host"],
        text="Listed by CF Team from their public page. They didn't apply and have no account here, and Christian Fitness doesn't endorse them.",
        correction=href("feedback", "correction"), hint="Name the professional in your note.")
    return f"""<article class="card card--pad sticky-aside" aria-labelledby="svc-name">
            <div class="service-detail__head">
              {service_avatar(sv, "2xl")}
              <div class="mini-row__body">
                <p class="eyebrow">{sv["role"]}</p>
                <h2 class="display service-detail__name" id="svc-name">{sv["name"]}</h2>
                <p class="service-detail__where">{icon("map-pin")} {sv["where"]}</p>
              </div>
            </div>
            <p class="lead service-detail__about">{sv["about"]}</p>
            <dl class="spec-list">
              <div><dt>Credentials</dt><dd>{sv["credentials"]}</dd></div>
              <div><dt>Rate</dt><dd>{sv["price"]}</dd></div>
            </dl>
            {note_html}
            <div class="actions-split">
              <button class="btn btn--secondary btn--md btn--grow" type="button">Contact on their website{icon("external-link")}</button>
            </div>
            <p class="service-detail__goes">Opens their own website in a new tab.</p>
          </article>"""


def svc_detail(sv: dict) -> str:
    av = image(sv["image"], "avatar avatar--2xl avatar--photo-square") if sv.get("image") else avatar(sv["initials"], size="2xl")
    # ADR 0061, ADR 0087: Danielle also owns a directory listing, so her card links to it.
    also = (f'\n            <p class="service-detail__also"><a class="text-link" href="{href("listing-profile", "person")}">Also in the directory</a></p>'
            if sv["id"] == "okafor" else "")
    return f"""<article class="card card--pad sticky-aside" aria-labelledby="svc-name">
            <div class="service-detail__head">
              {av}
              <div class="mini-row__body">
                <p class="eyebrow">{sv["role"]}</p>
                <h2 class="display service-detail__name" id="svc-name">{sv["name"]}</h2>
                <p class="service-detail__where">{icon("map-pin")} {sv["where"]}</p>
              </div>
            </div>
            <p class="lead service-detail__about">{sv["about"]}</p>
            <dl class="spec-list">
              <div><dt>Credentials</dt><dd>{sv["credentials"]}</dd></div>
              <div><dt>Rate</dt><dd>{sv["price"]}</dd></div>
            </dl>
            <p class="verified">{icon("badge-check")} Verified by Christian Fitness, March 2026</p>{also}
            <div class="actions-split">
              <button class="btn btn--primary btn--md btn--grow" type="button" data-mock-href="{href("request-booking")}">Request a booking</button>
              <a class="btn btn--secondary btn--md btn--grow" href="{href("messages", "direct")}">Message</a>
            </div>
          </article>"""


def services_page(body: str, active: str = "All") -> str:
    return f"""    <div class="container page">
      <h1 class="display page-title">Services</h1>
      <p class="subtitle subtitle--narrow">Find health and fitness professionals in the GTA.</p>
      <p><button class="btn btn--secondary btn--sm" type="button" data-mock-href="{href("apply-to-be-listed")}">Apply to be listed</button></p>
      {svc_chips(active)}
{body}
    </div>"""


s = screen("services", "page", "Services", route="/services", source=SRC + "Services (ahxe4g3aviYzxvXrWbnCHB)")


@s("default", "All five professionals; Danielle Okafor selected with her details, rate and booking actions.")
def _():
    return member_shell("services", services_page(f'<div class="split split--services">{svc_list(SERVICES, "okafor")}{svc_detail(SV["okafor"])}</div>'))


@s("selected", "Marcus Lee, RD selected from the full list.")
def _():
    return member_shell("services", services_page(f'<div class="split split--services">{svc_list(SERVICES, "lee")}{svc_detail(SV["lee"])}</div>'))


@s("filtered", "Nutrition filter: one professional, selected.")
def _():
    items = [x for x in SERVICES if x["category"] == "Nutrition"]
    return member_shell("services", services_page(f'<div class="split split--services">{svc_list(items, "lee")}{svc_detail(SV["lee"])}</div>', "Nutrition"))


@s("sourced", "A professional CF Team listed from their public page is selected: how they came to be listed, the source, a way to ask for a correction or removal, and one action to their own website; no booking or message.")
def _():
    items = [SOURCED_PRO, *SERVICES[:3]]
    return member_shell("services", services_page(f'<div class="split split--services">{svc_list(items, SOURCED_PRO["id"])}{sourced_detail(SOURCED_PRO)}</div>'))


@s("sourced-long", "A sourced professional with a long name and source host: both wrap and every link stays reachable.")
def _():
    items = [SOURCED_LONG, *SERVICES[:3]]
    return member_shell("services", services_page(f'<div class="split split--services">{svc_list(items, SOURCED_LONG["id"])}{sourced_detail(SOURCED_LONG)}</div>'))


@s("loading", "Services loading: list rows and the detail card as skeletons.")
def _():
    row = ('<li class="service-row"><span class="skeleton skeleton--avatar-xl"></span><div class="mini-row__body skeleton-stack">'
           '<span class="skeleton skeleton--text w-55"></span><span class="skeleton skeleton--text-sm w-80"></span></div></li>')
    det = ('<div class="card card--pad skeleton-stack sticky-aside"><div class="service-detail__head"><span class="skeleton skeleton--avatar-2xl"></span>'
           '<div class="mini-row__body skeleton-stack"><span class="skeleton skeleton--text-sm w-40"></span><span class="skeleton skeleton--title"></span></div></div>'
           '<span class="skeleton skeleton--text w-90"></span><span class="skeleton skeleton--text w-80"></span><span class="skeleton skeleton--button-block"></span></div>')
    return member_shell("services", services_page(loading_region("Loading professionals", f'<div class="split split--services"><ul class="card card--list">{row * 5}</ul>{det}</div>')))


@s("empty", "No professionals listed yet: says who will show here and points to events.")
def _():
    return member_shell("services", services_page(empty_block(
        "No professionals yet", "Trainers, dietitians, physios and counsellors in the GTA will show here. The first ones are on their way.",
        f'<a class="btn btn--primary btn--sm" href="{href("events")}">Browse events</a>')))


@s("error", "Services failed to load: retry in place.")
def _():
    return member_shell("services", services_page(error_block(
        "Professionals didn't load", "We couldn't reach Christian Fitness. Check your connection and try again.", retry="default.html", ref="CF-S8N2")))


# ===========================================================================
# Messages
# ===========================================================================
def conv_list(active: str | None, *, shown: bool, items=None) -> str:
    items = CONVERSATIONS if items is None else items
    rows = []
    for c in items:
        on = c["id"] == active
        unread = c["unread"] > 0
        pill = f'<span class="count-pill" aria-label="{c["unread"]} unread">{c["unread"]}</span>' if unread and not on else ""
        rows.append(f"""<li><a class="conversation" href="{conv_link(c)}"{' aria-current="true"' if on else ''}>
                {avatar(c["initials"], group=c.get("group", False))}
                <div class="mini-row__body">
                  <p class="mini-row__top"><span class="mini-row__name{' mini-row__name--unread' if unread else ''}">{c["name"]}</span><span class="mini-row__time">{c["time"]}</span></p>
                  <p class="mini-row__text{' mini-row__text--unread' if unread else ''}">{c["last"]}</p>
                </div>{pill}
              </a></li>""")
    return f"""<aside class="inbox__list{' inbox__list--shown' if shown else ''}" aria-labelledby="inbox-title">
          <h1 class="display inbox__title" id="inbox-title">Messages</h1>
          <ul class="inbox__items">{''.join(rows)}</ul>
        </aside>"""


def thread(c: dict, *, shown: bool, extra=(), draft: str = "", failed: bool = False) -> str:
    sub = (f'{c["members"]} members · Event group' if c.get("group") else "Personal trainer" if c["id"] == "okafor" else "Member")
    msgs = list(c["messages"]) + list(extra)
    items = ['<li class="thread__day">Today</li>']
    for i, (who, author, text, time) in enumerate(msgs):
        mine = who == "me"
        last_failed = failed and i == len(msgs) - 1
        auth = f'<p class="message__author">{author}</p>' if author and c.get("group") else ""
        foot = (f'<p class="message__error" role="alert">{icon("alert-circle", "icon--xs")}Not sent. <button type="button" data-mock-href="default.html">Try again</button></p>'
                if last_failed else f'<p class="message__time">{time}</p>')
        items.append(f"""<li class="message{' message--mine' if mine else ''}{' message--failed' if last_failed else ''}"><div class="message__wrap">{auth}
              <p class="message__bubble">{text}</p>{foot}</div></li>""")
    value = f' value="{draft}"' if draft else ""
    disabled = "" if draft else " disabled"
    return f"""<section class="thread{' thread--shown' if shown else ''}" aria-label="Conversation with {c["name"]}">
          <header class="thread__head">
            <a class="icon-button icon-button--sm thread__back" href="list.html" aria-label="Back to conversations">{icon("arrow-left", "icon--lg")}</a>
            {avatar(c["initials"], group=c.get("group", False), size="md")}
            <div class="mini-row__body"><p class="thread__name">{c["name"]}</p><p class="thread__sub">{sub}</p></div>
          </header>
          <ol class="thread__messages" aria-live="polite" data-scroll-end>{''.join(items)}</ol>
          <form class="composer">
            <label class="visually-hidden" for="composer">Message {c["name"]}</label>
            <input class="composer__input" id="composer" placeholder="Message {c["name"]}" autocomplete="off"{value}>
            <button class="composer__send" type="submit" aria-label="Send"{disabled}>{icon("send", "icon--lg")}</button>
          </form>
        </section>"""


def inbox(inner: str) -> str:
    return f"""    <div class="inbox">
      <div class="inbox__panel">
        {inner}
      </div>
    </div>"""


s = screen("messages", "page", "Messages", route="/messages", source=SRC + "Messages (4oNENb1MqEPprMu7oidNUV)")
NEW_MSG = ("me", None, "Yes! I'll bring my Bluetooth speaker.", "Now")


@s("default", "Sunrise 5K Crew group chat open; on phones the thread fills the screen with a back button.")
def _():
    return member_shell("messages", inbox(conv_list("sunrise-crew", shown=False) + thread(CV["sunrise-crew"], shown=True)), fill=True)


@s("list", "Conversation list as phones show it after Back; on desktop it matches default.")
def _():
    return member_shell("messages", inbox(conv_list("sunrise-crew", shown=True) + thread(CV["sunrise-crew"], shown=False)), fill=True)


@s("direct", "A one-to-one conversation with Danielle Okafor, personal trainer.")
def _():
    return member_shell("messages", inbox(conv_list("okafor", shown=False) + thread(CV["okafor"], shown=True)), fill=True)


@s("draft", "A message typed and ready: Send is enabled.")
def _():
    return member_shell("messages", inbox(conv_list("sunrise-crew", shown=False) + thread(CV["sunrise-crew"], shown=True, draft=NEW_MSG[2])), fill=True) + note(
        "Enter sends. The message appears at once with \"Sending…\"; the composer clears and keeps focus.", "bottom: 6rem; right: 1rem;")


@s("send-failed", "The last message didn't send: it stays in the thread, marked, with Try again.")
def _():
    return member_shell("messages", inbox(conv_list("sunrise-crew", shown=False) + thread(CV["sunrise-crew"], shown=True, extra=[NEW_MSG], failed=True)), fill=True)


@s("loading", "Messages loading: conversation rows and bubbles as skeletons.")
def _():
    row = ('<li class="conversation"><span class="skeleton skeleton--avatar"></span><div class="mini-row__body skeleton-stack">'
           '<span class="skeleton skeleton--text w-55"></span><span class="skeleton skeleton--text-sm w-90"></span></div></li>')
    lst = f'<aside class="inbox__list inbox__list--shown" aria-labelledby="inbox-title"><h1 class="display inbox__title" id="inbox-title">Messages</h1><ul class="inbox__items">{row * 4}</ul></aside>'
    th = ('<section class="thread" aria-label="Loading conversation"><div class="thread__head"><span class="skeleton skeleton--avatar"></span>'
          '<div class="mini-row__body skeleton-stack"><span class="skeleton skeleton--text w-40"></span><span class="skeleton skeleton--text-sm w-55"></span></div></div>'
          '<ol class="thread__messages" data-scroll-end><li class="message"><span class="skeleton skeleton--bubble"></span></li><li class="message"><span class="skeleton skeleton--bubble"></span></li>'
          '<li class="message message--mine"><span class="skeleton skeleton--bubble skeleton--bubble-short"></span></li></ol></section>')
    return member_shell("messages", loading_region("Loading messages", inbox(lst + th)), fill=True)


@s("empty", "No conversations yet: explains where chats come from and points to events.")
def _():
    body = f"""<div class="inbox__list inbox__list--shown inbox__list--full">
          <div class="inbox__notice">
            {empty_block("No messages yet", "Register for an event and you'll join its group chat. You can also message a professional from Services.", f'<a class="btn btn--primary btn--sm" href="{href("events")}">Browse events</a>', tag="h1", tight=True)}
          </div>
        </div>"""
    return member_shell("messages", inbox(body), fill=True, unread=0)


@s("error", "Messages failed to load: retry in place; the rest of the app still works.")
def _():
    body = f"""<div class="inbox__list inbox__list--shown inbox__list--full">
          <div class="inbox__notice">
            <h1 class="display inbox__title inbox__title--flush">Messages</h1>
            {error_block("Messages didn't load", "We couldn't reach the chat service. New messages are safe and will appear when you're reconnected.", retry="default.html", ref="CF-M2X7")}
          </div>
        </div>"""
    return member_shell("messages", inbox(body), fill=True, unread=0)


# ===========================================================================
# Profile
# ===========================================================================
def profile(p: dict, *, self_view: bool, going=None, groups=None, empty: bool = False) -> str:
    going = [e for e in EVENTS if e["registered"]] if going is None else going
    groups = [c for c in CONVERSATIONS if c.get("group")] if groups is None else groups
    if self_view:
        action = f'<button class="btn btn--secondary profile-hero__action" type="button" data-mock-href="{href("edit-profile")}">{icon("pencil")} Edit profile</button>'
    else:
        action = f'<a class="btn btn--primary btn--wide profile-hero__action" href="{href("messages")}">Message</a>'
    if empty:
        about = f"""<div class="empty-inline"><p class="empty-inline__text">Add a short bio so people at events know who you are.</p>
            <p class="empty-inline__action"><button class="btn btn--link btn--sm" type="button" data-mock-href="{href("edit-profile")}">Add a bio</button></p></div>"""
        goals = '<div class="empty-inline"><p class="empty-inline__text">What are you working toward this year? Goals you add show here.</p></div>'
        tags = '<div class="empty-inline"><p class="empty-inline__text">No interests yet.</p></div>'
    else:
        about = f'<p class="prose lead">{p["bio"]}</p>'
        goals = f'<ul class="goals">{"".join(f"<li>{g}</li>" for g in p["goals"])}</ul>'
        tags = '<div class="tag-list">' + "".join(f'<span class="tag">{i}</span>' for i in p["interests"]) + '</div>'
    if going:
        going_html = '<ul class="going-list">' + "".join(f"""<li><a class="going-item" href="{ev_link(e)}">
                  {image(e["image"], "going-item__image")}
                  <div class="mini-row__body"><p class="going-item__date">{e["weekday"]}, {e["month"]} {e["day"]}</p><p class="mini-row__name">{e["title"]}</p></div>
                </a></li>""" for e in going) + "</ul>"
    else:
        going_html = f'<div class="empty-inline"><p class="empty-inline__text">Not going to anything yet.</p><p class="empty-inline__action"><a class="text-link" href="{href("events")}">Browse events {icon("arrow-right")}</a></p></div>'
    if groups:
        groups_html = '<ul class="mini-list">' + "".join(f"""<li><a class="mini-row" href="{conv_link(c)}">
                  {avatar(c["initials"], group=True, size="md")}
                  <span class="mini-row__name u-grow">{c["name"]}</span><span class="mini-row__end">{c["members"]} members</span>
                </a></li>""" for c in groups) + "</ul>"
    else:
        groups_html = '<div class="empty-inline"><p class="empty-inline__text">Event group chats you join show here.</p></div>'
    church = f'<span>{icon("church")}{p["church"]}</span>' if p.get("church") else ""
    city = f'<span>{icon("map-pin")}{p["city"]}</span>' if p.get("city") else ""
    facts = f'<div class="profile-hero__facts">{church}{city}</div>' if church or city else ""
    return f"""    <section class="profile-hero">
      <div class="profile-hero__inner">
        <span class="profile-hero__avatar" aria-hidden="true">{p["initials"]}</span>
        <div class="profile-hero__body">
          <h1 class="display page-title">{p["name"]}</h1>
          <p class="profile-hero__meta">{p["joined"]}</p>
          {facts}
        </div>
        {action}
      </div>
    </section>
    <div class="container page">
      <div class="split split--profile split--flush">
        <div>
          <h2 class="display section-title">About</h2>
          {about}
          <h2 class="display section-title mt-section">Goals this year</h2>
          {goals}
          <h2 class="display section-title mt-section">Into</h2>
          {tags}
        </div>
        <aside class="aside-stack" aria-label="Events and groups">
          <section aria-labelledby="going-title"><h2 class="display section-title" id="going-title">Going to</h2>{going_html}</section>
          <section aria-labelledby="groups-title"><h2 class="display section-title" id="groups-title">Groups</h2>{groups_html}</section>
        </aside>
      </div>
    </div>"""


s = screen("profile", "page", "Profile", route="/profile", source=SRC + "Profile (mcTAGhbYY6BhJ9YfwMksWP)")


@s("default", "Grace's own profile: bio, goals, interests, events she's going to and her groups, with Edit profile.")
def _():
    return member_shell("profile", profile(ME, self_view=True))


@s("member", "Another member's profile (Michael Chen) at /members/:id: Message replaces Edit profile.")
def _():
    return member_shell("profile", profile(MICHAEL, self_view=False, going=[EV["sunrise-5k"]], groups=[CV["sunrise-crew"]]))


@s("loading", "Profile loading: header and sections as skeletons.")
def _():
    body = """    <section class="profile-hero"><div class="profile-hero__inner"><span class="skeleton skeleton--avatar-profile"></span>
      <div class="profile-hero__body skeleton-stack"><h1 class="visually-hidden">Loading profile</h1><span class="skeleton skeleton--title-lg w-50"></span><span class="skeleton skeleton--text w-40"></span><span class="skeleton skeleton--text w-55"></span></div></div></section>
    <div class="container page"><div class="split split--profile split--flush">
      <div class="skeleton-stack"><span class="skeleton skeleton--title w-20"></span><span class="skeleton skeleton--text w-90"></span><span class="skeleton skeleton--text w-80"></span></div>
      <div class="skeleton-stack"><span class="skeleton skeleton--title w-30"></span><span class="skeleton skeleton--tile"></span><span class="skeleton skeleton--tile"></span></div>
    </div></div>"""
    return member_shell("profile", loading_region("Loading profile", body))


@s("empty", "A brand-new profile: each empty section says what goes there; Edit profile is the one action.")
def _():
    p = dict(ME, church="", city="", joined="Member since today")
    return member_shell("profile", profile(p, self_view=True, going=[], groups=[], empty=True), unread=0)


@s("error", "Profile failed to load: retry in place.")
def _():
    body = f"""    <div class="container page">
      <h1 class="display page-title">Profile</h1>
      {error_block("Your profile didn't load", "We couldn't reach Christian Fitness. Check your connection and try again.", retry="default.html", back=("Back to home", href("home")))}
    </div>"""
    return member_shell("profile", body, unread=0)


# ===========================================================================
# System pages
# ===========================================================================
def system(code: str, title: str, text: str, actions: str, *, ic: str, container: bool = True) -> str:
    block = f"""      <div class="empty-state empty-state--system">
        <p class="system__code" aria-hidden="true">{code}</p>
        <h1 class="display page-title system__title" tabindex="-1">{title}</h1>
        <p class="empty-state__text">{text}</p>
        <div class="empty-state__actions">{actions}</div>
      </div>"""
    # The admin shell's page area already pads the content; the member shell needs the container.
    return f"""    <div class="container page">
{block}
    </div>""" if container else block


# The server-error reference: CF- and the first eight hex digits of the request's trace id (L2-043 AC3).
REFERENCE = "CF-4BF92F35"
SERVER_ERROR_TEXT = "That's on us, not you, and we've been notified. Try again in a moment."


def server_error_text(reference: str | None) -> str:
    return SERVER_ERROR_TEXT + (f" If it keeps happening, quote reference {reference}." if reference else "")


NA_SYSTEM = {"loading": "A system page renders without loading data.", "empty": "Not a collection.", "error": "This page is itself the error state."}

s = screen("not-found", "page", "Page not found", route="/**", group="System", source="Derived: system page in the member shell.", not_applicable=NA_SYSTEM)


@s("default", "404: the link is old or the page moved; ways home and to events.")
def _():
    return member_shell("", system("404", "Page not found", "That link may be old, or the page has moved. Everything else is right where you left it.",
                                   f'<a class="btn btn--primary btn--sm" href="{href("home")}">Go to home</a><a class="btn btn--secondary btn--sm" href="{href("events")}">Browse events</a>', ic="compass"))


s = screen("server-error", "page", "Something went wrong", route="(any, on a 500)", group="System", source="Derived: system page in the member shell.", not_applicable=NA_SYSTEM)


def member_server_error(reference: str | None) -> str:
    # Try again is a link: it loads the URL that failed again from the server (L2-043 AC6).
    return member_shell("", system("500", "Something went wrong", server_error_text(reference),
                                   f'<a class="btn btn--primary btn--sm" href="{href("home")}">{icon("rotate-cw")}Try again</a><a class="btn btn--secondary btn--sm" href="{href("home")}">Go to home</a>', ic="alert-circle"))


@s("default", "500: our fault, we've been told, try again; with a reference code for support.")
def _():
    return member_server_error(REFERENCE)


@s("no-reference", "500 without a reference (the response carried none): the same page without the reference sentence.")
def _():
    return member_server_error(None)


s = screen("offline", "page", "Offline", route="(any, no connection and nothing cached)", group="System", source="Derived: system page in the member shell.", not_applicable=NA_SYSTEM)


@s("default", "No connection and nothing loaded yet: ways to retry or go home.")
def _():
    return member_shell("", system("Offline", "You're offline", "Check your Wi-Fi or data, then try again when you're back online.",
                                   f'<a class="btn btn--primary btn--sm" href="{href("home")}">{icon("rotate-cw")}Try again</a><a class="btn btn--secondary btn--sm" href="{href("home")}">Go to home</a>', ic="wifi-off"),
                        unread=0)
