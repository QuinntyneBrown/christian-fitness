"""Member web app: an event series, the directory and a listing's profile.
Layout and copy follow the Magic Patterns prototype "Christian Fitness" frames Event Series, Directory and Listing Profile."""
from __future__ import annotations

from cf_data import EASTSIDE, EV, KIND_BLURB, KIND_PLURAL, LISTING_KINDS, LISTINGS, LS, SR, hosted_by
from cf_ui import (CUR, busy_label, empty_block, error_block, form_alert, href, icon, image, listing_mark, loading_region,
                   member_shell, screen, verified_badge)
from overlays import dialog, over_member
from screens_member import SRC, ev_link, host_card, series_link, session_meter, source_note


# ===========================================================================
# Event series
# ===========================================================================
def session_row(x: dict, *, joined: bool, pickable: bool, picked: tuple, full: tuple = (), held: tuple | None = None) -> str:
    """full: session numbers with no place left (read "Full" while picking, ADR 0102); held: a joined
    member's dates to come when they gave some up, each to-come row then reads Registered or Not going."""
    past, cancelled, nxt = x["status"] == "past", x["status"] == "cancelled", x["status"] == "next"
    mod = " session-row--next" if nxt else " session-row--past" if past else " session-row--cancelled" if cancelled else ""
    if pickable and not past and not cancelled and x["n"] in full and x["n"] not in picked:
        end = '<span class="session-row__status">Full</span>'
    elif pickable and not past and not cancelled:
        end = (f'<label class="check"><input class="check__box" type="checkbox" name="dates" value="{x["n"]}"'
               f'{" checked" if x["n"] in picked else ""}> <span>Drop in<span class="visually-hidden"> on {x["weekday"]}, {x["month"]} {x["day"]}</span></span></label>')
    elif past:
        word = "Done" if not joined else "Missed" if x["attended"] is False else "Not recorded"
        end = (f'<span class="session-row__came">{icon("check")}You came</span>' if x["attended"] is True
               else f'<span class="session-row__status">{word}</span>')
    elif cancelled:
        end = '<span class="session-row__status">Cancelled</span>'
    elif x["event"]:
        end = f'<a class="btn btn--secondary btn--xs" href="{ev_link(EV[x["event"]])}">Details<span class="visually-hidden"> of session {x["n"]}</span> {icon("arrow-right", "icon--xs")}</a>'
    else:
        end = ""
    mark = ("" if held is None or past or cancelled else " · Registered" if x["n"] in held else " · Not going")
    return f"""<li class="session-row{mod}">
              <div class="session-row__date" aria-hidden="true"><span class="session-row__month">{x["month"]}</span><span class="session-row__day">{x["day"]}</span></div>
              <div class="session-row__body">
                <p class="session-row__meta">Session {x["n"]} · {x["weekday"]}<span class="visually-hidden">, {x["month"]} {x["day"]}</span>{" · Next up" if nxt else ""}{mark}</p>
                <p class="session-row__topic">{x["topic"]}</p>
              </div>
              <div class="session-row__end">{end}</div>
            </li>"""


def plan_option(value: str, title: str, note: str, price: str, *, on: bool, disabled: bool = False) -> str:
    return f"""<label class="plan-option">
                  <input class="plan-option__input" type="radio" name="plan" value="{value}"{" checked" if on else ""}{" disabled" if disabled else ""}>
                  <span class="plan-option__body"><span class="plan-option__title">{title}</span><span class="plan-option__note">{note}</span></span>
                  <span class="plan-option__price">{price}</span>
                </label>"""


def series_panel(sr: dict, mode: str, picked: tuple, kept: tuple = (), held: tuple | None = None) -> str:
    """mode: joined | joined-change | join | joining | failed | drop | booking | booked | change | full;
    kept: the sessions already dropped in on, which keep the drop-in price after a join (ADR 0101);
    held: a joined member's dates to come when they gave some up (ADR 0102)."""
    remaining = [x for x in sr["sessions"] if x["status"] in ("next", "upcoming")]
    past = sum(1 for x in sr["sessions"] if x["status"] == "past")
    attended = sum(1 for x in sr["sessions"] if x["attended"] is True)
    recorded = sum(1 for x in sr["sessions"] if x["status"] == "past" and x["attended"] is not None)
    came = f"Came to {attended} of {recorded}" if recorded else "Attendance not recorded yet"
    paid = sr["series_price"] != "Free"
    if mode in ("joined", "joined-change"):
        pay = ('<p class="register__note register__note--start">Pay the host at your first session, by cash or e-transfer. '
               "You won't be charged online.</p>" if paid else "")
        if kept:
            one = len(kept) == 1
            numbers = " and ".join(str(n) for n in kept)
            which = "session" if one else "sessions"
            pay += ('<p class="register__note register__note--start">' + "You'd" + f' already booked {which} {numbers}, '
                    f'so {"it stays" if one else "they stay"} at the drop-in price ({sr["drop_in"]}{"" if one else " each"}). '
                    'Your other dates are at the series price.</p>')
        confirmed = ("You're in for every session" if held is None
                     else f"You're in for {len(held)} of {len(remaining)} sessions to come")
        if mode == "joined-change":
            return f"""<p class="register__confirmed" role="status">{icon("check", "icon--lg")}{confirmed}</p>
              {pay}
              <div class="register__state">
                <button class="btn btn--primary btn--lg btn--block" type="button" data-mock-href="{href("stop-dates")}">Save dates</button>
                <button class="btn btn--quiet mt-3" type="button" data-mock-href="{href("event-series", "joined")}">Cancel</button>
              </div>"""
        return f"""<p class="register__confirmed" role="status">{icon("check", "icon--lg")}{confirmed}</p>
              {pay}
              <div class="series-progress">
                <p class="series-progress__head"><span class="series-progress__label">Your progress</span><span class="series-progress__count">{came}</span></p>
                {session_meter(sr, mine=True)}
              </div>
              <div class="btn-grid mt-3">
                <button class="btn btn--secondary btn--sm" type="button" data-mock-href="{href("toast", "info")}">{icon("calendar-plus")}All dates</button>
                <a class="btn btn--secondary btn--sm" href="{href("messages")}">{icon("message-circle")}Group chat</a>
              </div>
              <button class="btn btn--quiet mt-3" type="button" data-mock-href="{href("event-series", "joined-change")}">Change dates</button>
              <button class="btn btn--quiet mt-3" type="button" data-mock-href="{href("leave-series")}">Leave the series</button>"""
    if mode == "booked":
        n = len(picked)
        pay = f' Pay {sr["drop_in"]} to the host at each session; online payment is not available yet.' if sr["drop_in"] != "Free" else ""
        return f"""<p class="register__confirmed" role="status">{icon("check", "icon--lg")}Registered for {n} {"date" if n == 1 else "dates"}</p>
              <p class="register__note register__note--start">Sessions {", ".join(str(i) for i in sorted(picked))}. You can add more dates any time.{pay}</p>
              <button class="btn btn--quiet mt-3" type="button" data-mock-href="{href("event-series", "change-dates")}">Change dates</button>"""
    full = mode == "full"
    change = mode == "change"
    drop = mode in ("drop", "booking", "refused", "change") or full
    n = len(picked)
    drop_note = (f"{n} picked below" if n else "Tick dates in the list") if drop else "Come when you can"
    if change:
        label, target = "Save dates", href("stop-dates")
    elif drop:
        label = f'Register for {n} {"date" if n == 1 else "dates"}' if n else "Pick a date first"
        target = href("event-series", "booked")
    else:
        label, target = "Join the series", href("event-series", "joined")
    busy = mode in ("joining", "booking")
    if busy:
        label = busy_label("Joining…" if mode == "joining" else "Registering…")
    disabled = ' disabled aria-busy="true"' if busy else " disabled" if drop and not n and not change else ""
    error = ('<p class="register__error" role="alert">We couldn\'t sign you up. Try again in a moment.</p>' if mode == "failed"
             else '<p class="register__error" role="alert">Sat May 9 is full. Untick it and try again.</p>' if mode == "refused" else "")
    cancel = (f'<button class="btn btn--quiet mt-3" type="button" data-mock-href="{href("event-series", "booked")}">Cancel</button>\n                '
              if change else "")
    spots = "Series full" if full else f'{sr["capacity"] - sr["enrolled"]} of {sr["capacity"]} spots left'
    every_note = "Every place in the series is taken" if full else "Your spot is held each week"
    return f"""<div class="register__head"><h2 class="series-panel__title">Sign up</h2><p class="register__spots">{spots}</p></div>
              <fieldset class="plan-list">
                <legend class="visually-hidden">How would you like to come?</legend>
                {plan_option("all", f"Every session ({len(remaining)} left)", every_note, sr["series_price"], on=not drop, disabled=full or busy)}
                {plan_option("drop", "Pick dates to drop in", drop_note, "Free" if sr["drop_in"] == "Free" else f'{sr["drop_in"]} each', on=drop, disabled=busy)}
              </fieldset>
              <div class="register__state">
                {error}<button class="btn btn--primary btn--lg btn--block" type="button"{disabled} data-mock-href="{target}">{label}</button>
                {cancel}<p class="register__note">One group chat for the whole series.</p>
              </div>"""


def series_page(sr: dict, mode: str, picked: tuple = (), kept: tuple = (), full: tuple = (), held: tuple | None = None) -> str:
    joined = mode in ("joined", "joined-change")
    pickable = mode in ("drop", "booking", "refused", "full", "change", "joined-change")
    remaining = sum(1 for x in sr["sessions"] if x["status"] in ("next", "upcoming"))
    past = sum(1 for x in sr["sessions"] if x["status"] == "past")
    rows = "".join(session_row(x, joined=joined, pickable=pickable, picked=picked, full=full,
                               held=None if mode == "joined-change" else held) for x in sr["sessions"])
    return f"""    <div class="container page--detail">
      <a class="back-link" href="{href("events", "series")}">{icon("arrow-left")} All events</a>
      {image(sr["image"], "banner-image banner-image--wide")}
      <div class="split split--detail">
        <div>
          <p class="eyebrow eyebrow--icon">{icon("repeat")}{sr["category"]} series · {len(sr["sessions"])} sessions</p>
          <h1 class="display detail-title">{sr["title"]}</h1>
          <dl class="facts">
            <div class="facts__item">{icon("calendar-plus", "facts__icon")}<div><dt>{sr["cadence"]}, {sr["time"]}</dt><dd>{sr["range"]}</dd></div></div>
            <div class="facts__item">{icon("map-pin", "facts__icon")}<div><dt>{sr["place"]}</dt><dd>{sr["area"]}, Toronto</dd></div></div>
          </dl>
          <p class="prose lead series-summary">{sr["summary"]}</p>
          <section class="block-section" aria-labelledby="sessions-title">
            <div class="section-head">
              <h2 class="display section-title" id="sessions-title">Sessions</h2>
              <p class="section-head__note">{past} done · {remaining} to go</p>
            </div>
            <ol class="list-ruled session-list">{rows}</ol>
          </section>
        </div>
        <aside class="sticky-aside" aria-label="Sign up">
          <div class="card card--pad-sm">
              {series_panel(sr, mode, picked, kept, held)}
          </div>
          {host_card(sr["host"], kind=False)}
        </aside>
      </div>
    </div>"""


C25K, BOOTCAMP = SR["couch-to-5k"], SR["park-bootcamp"]

s = screen("event-series", "page", "Event series", route="/events/series/:id", source=SRC + "Event Series (ojTg9D89s5DPcdkwWkUxKm)",
           not_applicable={"empty": "One series, not a collection; a missing series is the not-found page."})


@s("default", "Couch to 5K Run Club, which Grace has joined: every session with what happened or what is next, her progress, all dates, group chat and \"Leave the series\".")
def _():
    return member_shell("events", series_page(C25K, "joined"))


@s("not-joined", "Saturday Park Bootcamp, not joined: sign up for every remaining session at the series price, or pick dates to drop in.")
def _():
    return member_shell("events", series_page(BOOTCAMP, "join"))


@s("joining", "Join the series pressed: button busy, the two options read-only until the spot is confirmed.")
def _():
    return member_shell("events", series_page(BOOTCAMP, "joining"))


@s("joined", "A paid series just joined: \"You're in for every session\", how to pay, progress, all dates and group chat.")
def _():
    return member_shell("events", series_page(dict(BOOTCAMP, joined=True, enrolled=39), "joined"))


@s("joined-drop-in", "A paid series just joined by a member who had dropped in on session 4: that date stays at the drop-in price, the others at the series price (L2-052 AC4; ADR 0101).")
def _():
    return member_shell("events", series_page(dict(BOOTCAMP, joined=True, enrolled=39), "joined", kept=(4,)))


@s("failed", "Join the series pressed but the request failed: a generic message above the button, which stays usable.")
def _():
    return member_shell("events", series_page(BOOTCAMP, "failed"))


@s("drop-in-none", "\"Pick dates to drop in\" chosen, nothing ticked yet: each open date gets a Drop in tick box and the button reads \"Pick a date first\".")
def _():
    return member_shell("events", series_page(BOOTCAMP, "drop"))


@s("drop-in", "Two dates ticked (sessions 4 and 6): the button reads \"Register for 2 dates\".")
def _():
    return member_shell("events", series_page(BOOTCAMP, "drop", (4, 6)))


@s("drop-in-full", "Register pressed for sessions 4 and 6 but Sat May 9 filled meanwhile: the refusal names the date above the button, the ticks stay and nothing is registered.")
def _():
    return member_shell("events", series_page(BOOTCAMP, "refused", (4, 6)))


@s("booking", "Register for 2 dates pressed: the button reads \"Registering…\" and is busy, the two options read-only until the places are confirmed (ADR 0102).")
def _():
    return member_shell("events", series_page(BOOTCAMP, "booking", (4, 6)))


@s("booked", "Registered for the two dates: which sessions, how to pay, and \"Change dates\".")
def _():
    return member_shell("events", series_page(BOOTCAMP, "booked", (4, 6)))


@s("change-dates", "\"Change dates\" pressed after booking sessions 4 and 6, then session 6 unticked: the held dates come back ticked and \"Save dates\" asks to stop going in a dialog; Cancel keeps them (L2-053 AC3, AC4; ADR 0102).")
def _():
    return member_shell("events", series_page(BOOTCAMP, "change", (4,)))


@s("joined-change", "A joined member chose \"Change dates\" and unticked session 5: every date to come has a tick box, \"Save dates\" asks to stop going in a dialog (L2-053 AC6; ADR 0102).")
def _():
    return member_shell("events", series_page(dict(BOOTCAMP, joined=True, enrolled=39), "joined-change", (4, 6, 7, 8)))


@s("joined-changed", "A joined member who stopped going to session 5: it reads \"Not going\" and the dates still held \"Registered\"; \"You're in for 4 of 5 sessions to come\" (L2-053 AC6; ADR 0102).")
def _():
    return member_shell("events", series_page(dict(BOOTCAMP, joined=True, enrolled=39), "joined", held=(4, 6, 7, 8)))


@s("full", "Every place at session 6 is taken, so the series is full: \"Series full\", the every-session option is unavailable, session 6 reads \"Full\" with no tick box, and the other dates can still be picked to drop in; no waitlist (L2-053 AC7; ADR 0102).")
def _():
    return member_shell("events", series_page(dict(BOOTCAMP, enrolled=50), "full", full=(6,)))


@s("loading", "Series loading: banner, title, facts, session rows and the sign-up panel as skeletons.")
def _():
    row = ('<li class="session-row"><span class="skeleton skeleton--date"></span><div class="session-row__body skeleton-stack">'
           '<span class="skeleton skeleton--text-sm w-30"></span><span class="skeleton skeleton--text w-80"></span></div></li>')
    body = f"""    <div class="container page--detail">
      <a class="back-link" href="{href("events", "series")}">{icon("arrow-left")} All events</a>
      <span class="skeleton skeleton--image-banner skeleton--image-banner-wide"></span>
      <div class="split split--detail">
        <div class="skeleton-stack">
          <span class="skeleton skeleton--text-sm w-30"></span>
          <h1 class="visually-hidden">Loading series</h1>
          <span class="skeleton skeleton--title-lg"></span>
          <div class="facts"><span class="skeleton skeleton--text w-80"></span><span class="skeleton skeleton--text w-80"></span></div>
          <span class="skeleton skeleton--text w-90"></span>
          <ol class="list-ruled session-list block-section">{row * 4}</ol>
        </div>
        <div class="card card--pad-sm skeleton-stack sticky-aside"><span class="skeleton skeleton--title w-30"></span><span class="skeleton skeleton--button-block"></span><span class="skeleton skeleton--button-block"></span><span class="skeleton skeleton--text-sm w-80"></span></div>
      </div>
    </div>"""
    return member_shell("events", loading_region("Loading series", body))


@s("error", "Series failed to load: back link stays; retry or return to all events.")
def _():
    body = f"""    <div class="container page--detail">
      <a class="back-link" href="{href("events", "series")}">{icon("arrow-left")} All events</a>
      <h1 class="visually-hidden">Event series</h1>
      {error_block("This series didn't load", "We couldn't reach Christian Fitness. Your place, if you have one, is safe.", retry="default.html", back=("All events", href("events", "series")), ref="CF-S5T3")}
    </div>"""
    return member_shell("events", body)


# --- Leave the series (dialog) -------------------------------------------------
def leave_series(*, busy: bool = False, failed: bool = False) -> str:
    alert = ('<div class="dialog__alert">' + form_alert("We couldn't take you out of the series", "You still have your place. Try again in a moment.") + "</div>"
             if failed else "")
    keep = f'<button class="btn btn--secondary btn--grow" type="button" data-mock-href="{href("event-series")}"{" disabled" if busy else " autofocus"}>Stay in the series</button>'
    leave = (f'<button class="btn btn--primary btn--grow" type="submit" disabled aria-busy="true">{busy_label("Leaving…")}</button>' if busy
             else f'<button class="btn btn--primary btn--grow" type="submit" data-mock-href="{href("event-series", "not-joined")}">Leave the series</button>')
    body = f"""{alert}<p class="prose">Your place at the 5 sessions still to come goes back to other members, and you leave the series' group chat. You can join again while places are left.</p>"""
    return over_member("events", series_page(C25K, "joined"),
                       dialog("Leave the series?", body, keep + leave, sub="Couch to 5K Run Club · every Tuesday to May 26"))


s = screen("leave-series", "dialog", "Leave a series", opens_from="event-series",
           source="Derived: the Event Series frame's \"Leave the series\" action, confirmed in a dialog as cancelling a registration is (ADR 0034).",
           not_applicable={"invalid": "A confirmation with nothing to type."})


@s("default", "Confirm leaving: what is given up and that joining again is possible; focus starts on \"Stay in the series\".")
def _():
    return leave_series()


@s("busy", "Leave the series pressed: button busy, the other disabled.")
def _():
    return leave_series(busy=True)


@s("failed", "Leaving failed: a message in the dialog; the member still has their place.")
def _():
    return leave_series(failed=True)


# --- Stop going to dates (dialog) -----------------------------------------------
def stop_dates(*, busy: bool = False, failed: bool = False) -> str:
    alert = ('<div class="dialog__alert">' + form_alert("We couldn't take you off those dates", "You still have your places. Try again in a moment.") + "</div>"
             if failed else "")
    keep = f'<button class="btn btn--secondary btn--grow" type="button" data-mock-href="{href("event-series", "change-dates")}"{" disabled" if busy else " autofocus"}>Keep my dates</button>'
    stop = (f'<button class="btn btn--primary btn--grow" type="submit" disabled aria-busy="true">{busy_label("Stopping…")}</button>' if busy
            else f'<button class="btn btn--primary btn--grow" type="submit" data-mock-href="{href("event-series", "booked")}">Stop going</button>')
    body = f'{alert}<p class="prose">Your place goes to someone else. You can register for these dates again while places are left.</p>'
    return over_member("events", series_page(BOOTCAMP, "change", (7,)),
                       dialog("Stop going to 2 dates?", body, keep + stop, sub="Saturday Park Bootcamp · Sat Apr 25 and Sat May 9"))


s = screen("stop-dates", "dialog", "Stop going to dates", opens_from="event-series",
           source="Derived: unticking held drop-in dates and saving, confirmed in a dialog as cancelling a registration is (L2-053 AC4, ADR 0034).",
           not_applicable={"invalid": "A confirmation with nothing to type."})


@s("default", "Confirm stopping two held dates: \"Your place goes to someone else\"; focus starts on \"Keep my dates\".")
def _():
    return stop_dates()


@s("busy", "Stop going pressed: button busy, the other disabled.")
def _():
    return stop_dates(busy=True)


@s("failed", "Stopping failed: a message in the dialog; the member keeps the places.")
def _():
    return stop_dates(failed=True)


# ===========================================================================
# Directory
# ===========================================================================
PROFILE_STATE = {"lakeshore-runners": "default", "okafor": "person", "cf-team": "one-off", "northline": "unverified"}


def listing_link(l: dict) -> str:
    return href("listing-profile", PROFILE_STATE.get(l["id"], "default"))


def follow_button(l: dict, *, big: bool = False, following: bool | None = None) -> str:
    on = l["following"] if following is None else following
    cls = "follow follow--lg" if big else "follow"
    return (f'<button class="{cls}" type="button" aria-pressed="{"true" if on else "false"}">'
            f'{icon("check") if on else ""}Follow<span class="visually-hidden"> {l["name"]}</span></button>')


def listing_row(l: dict) -> str:
    sr, ev = hosted_by(l["id"])
    hosting = len(sr) + len(ev)
    hosting_html = (f'<span class="listing-row__hosting listing-row__hosting--some">{hosting} hosting</span>' if hosting
                    else '<span class="listing-row__hosting">No events yet</span>')
    return f"""<li class="listing-row">
            <a class="listing-row__link" href="{listing_link(l)}">
              {listing_mark(l)}
              <span class="listing-row__body">
                <span class="listing-row__name"><span>{l["name"]}</span>{verified_badge() if l["verified"] else ''}</span>
                <span class="listing-row__tagline">{l["tagline"]}</span>
                <span class="listing-row__area listing-row__area--inline">{icon("map-pin", "icon--xs")}{l["area"]}</span>
              </span>
              <span class="listing-row__area listing-row__area--col">{icon("map-pin")}<span>{l["area"]}</span></span>
              {hosting_html}
            </a>
            {follow_button(l)}
          </li>"""


def kind_chips(active: str, counts: dict | None = None) -> str:
    chips = []
    for k in ["All"] + LISTING_KINDS:
        n = (counts or {}).get(k, len(LISTINGS) if k == "All" else sum(1 for l in LISTINGS if l["kind"] == k))
        link = href("directory") if k == "All" else href("directory", "filtered")
        chips.append(f'<a class="chip" href="{link}"{CUR if k == active else ""}>{KIND_PLURAL[k]}<span class="chip__count">{n}</span></a>')
    return f'<nav class="chip-bar chip-bar--scroll" aria-label="Filter the directory by kind">{"".join(chips)}</nav>'


def directory_page(body: str, *, active: str = "All", search: str = "", counts: dict | None = None) -> str:
    value = f' value="{search}"' if search else ""
    return f"""    <div class="container page">
      <div class="page-head">
        <div>
          <h1 class="display page-title">Directory</h1>
          <p class="subtitle subtitle--narrow">The churches, clubs, coaches and companies behind every event. Follow one to see their new dates first.</p>
          <p class="page-head__more"><a class="text-link text-link--ui" href="{href("suggest-listing")}">Know someone who belongs here? Suggest a listing</a></p>
        </div>
        <form class="search search--wide" role="search">
          <label class="visually-hidden" for="directory-search">Search the directory</label>
          {icon("search", "search__icon")}
          <input class="search__input" id="directory-search" type="search" placeholder="Search names, areas, sports"{value}>
        </form>
      </div>
      {kind_chips(active, counts)}
{body}
    </div>"""


def groups(listings, *, headed: bool = True) -> str:
    out = []
    for k in LISTING_KINDS:
        items = [l for l in listings if l["kind"] == k]
        if not items:
            continue
        head = (f'<div class="directory-group__head"><h2 class="display section-title">{KIND_PLURAL[k]}</h2>'
                f'<p class="directory-group__blurb">{KIND_BLURB[k]}</p></div>' if headed else "")
        out.append(f'<section class="directory-group">{head}<ul class="card card--list">{"".join(listing_row(l) for l in items)}</ul></section>')
    return f'<div class="directory-groups">{"".join(out)}</div>'


s = screen("directory", "page", "Directory", route="/directory", source=SRC + "Directory (tuLevfQerEwXUKLKRDMz4P)")


@s("default", "Every listing grouped by kind (organizations, people, instructors, ambassadors, companies, church ministries): name, verified mark, tagline, area, what it hosts and Follow.")
def _():
    return member_shell("directory", directory_page(groups(LISTINGS)))


@s("filtered", "Instructors chosen: one ungrouped list of the two instructors; the chip counts stay.")
def _():
    return member_shell("directory", directory_page(groups([l for l in LISTINGS if l["kind"] == "Instructor"], headed=False), active="Instructor"))


@s("search", "\"running\" typed: listings whose name, tagline, area or focus match, still grouped by kind.")
def _():
    hits = [l for l in LISTINGS if any("running" in t.lower() for t in [l["name"], l["tagline"], l["area"], *l["focus"]])]
    return member_shell("directory", directory_page(groups(hits), search="running"))


@s("loading-more", "The end of the list reached: the next 50 are on their way, a spinner under the groups.")
def _():
    more = ('<div class="feed-end"><span class="spinner" role="status"><span class="spinner__ring" aria-hidden="true"></span>'
            '<span>Loading more listings…</span></span></div>')
    return member_shell("directory", directory_page(groups(LISTINGS) + more))


@s("more-error", "The next 50 did not load: the groups stay, with Try again under them.")
def _():
    more = ('<div class="feed-end"><div class="inline-error" role="alert">' + icon("alert-circle") +
            '<div class="inline-error__body"><p class="inline-error__title">More listings didn\'t load.</p>'
            '<p>The ones above are still here.</p><button class="inline-error__retry" type="button">Try again</button></div></div></div>')
    return member_shell("directory", directory_page(groups(LISTINGS) + more))


@s("capped", "100 listings shown: the list stops with a note, since more would slow the page.")
def _():
    note = '<div class="feed-end"><p>Showing the first 200. Narrow your search.</p></div>'
    return member_shell("directory", directory_page(groups(LISTINGS) + note))


@s("no-results", "\"aquafit\" typed: nothing matches; Clear search and Suggest a listing.")
def _():
    return member_shell("directory", directory_page(empty_block(
        "No one by that name yet", "Nothing in the directory matches “aquafit”. Know someone who should be listed? Our team checks every suggestion.",
        f'<a class="btn btn--primary btn--sm" href="default.html">Clear search</a>'
        f'<a class="btn btn--secondary btn--sm" href="{href("suggest-listing")}">Suggest a listing</a>', tag="p"),
        search="aquafit"))


@s("loading", "Directory loading: two groups of row skeletons; the heading, search and kind chips are already there.")
def _():
    row = ('<li class="listing-row"><div class="listing-row__link"><span class="skeleton skeleton--avatar skeleton--square"></span>'
           '<div class="listing-row__body skeleton-stack"><span class="skeleton skeleton--text w-40"></span>'
           '<span class="skeleton skeleton--text-sm w-80"></span></div></div><span class="skeleton skeleton--button-sm"></span></li>')
    group = f'<section class="directory-group"><span class="skeleton skeleton--title w-20"></span><ul class="card card--list">{row * 3}</ul></section>'
    return member_shell("directory", directory_page(loading_region("Loading the directory", f'<div class="directory-groups">{group * 2}</div>'),
                                                    counts={k: "…" for k in ["All"] + LISTING_KINDS}))


@s("empty", "Derived: no listings published yet: says so and points to events.")
def _():
    return member_shell("directory", directory_page(empty_block(
        "No listings yet", "Churches, clubs, coaches and companies appear here once our team has checked them.",
        f'<a class="btn btn--primary btn--sm" href="{href("events")}">Browse events</a>'), counts={k: 0 for k in ["All"] + LISTING_KINDS}))


@s("error", "Directory failed to load: the heading, search and kind chips stay; retry in place.")
def _():
    return member_shell("directory", directory_page(error_block(
        "The directory didn't load", "We couldn't reach Christian Fitness. Check your connection and try again.", retry="default.html", ref="CF-L8D1"),
        counts={k: "…" for k in ["All"] + LISTING_KINDS}))


@s("follow-failed", "Derived: Follow pressed but the request failed: the button goes back to Follow and a toast says so.")
def _():
    toast = ('<section class="toast-region" aria-label="Notifications"><div class="toast toast--danger" role="alert">' + icon("alert-circle") +
             '<div class="toast__body"><p class="toast__title">We couldn\'t follow Faith &amp; Footwork</p><p class="toast__text">Try again in a moment.</p></div>'
             '<button class="icon-button icon-button--sm toast__close" type="button" aria-label="Dismiss">' + icon("x") + '</button></div></section>')
    return member_shell("directory", directory_page(groups(LISTINGS)), after=toast)


# ===========================================================================
# Listing profile
# ===========================================================================
def hosting_rows(l: dict) -> str:
    sr_list, ev_list = hosted_by(l["id"])
    if not sr_list and not ev_list:
        return f'<p class="hosting__empty">{l["name"]} isn\'t hosting anything right now. Follow to hear when they post a date.</p>'
    rows = []
    for sr in sr_list:
        nxt = next((x for x in sr["sessions"] if x["status"] == "next"), None)
        left = sum(1 for x in sr["sessions"] if x["status"] in ("next", "upcoming"))
        when = f'Next: {nxt["weekday"]} {nxt["month"]} {nxt["day"]}, {sr["time"]}' if nxt else sr["range"]
        rows.append(f"""<li><a class="hosting-row" href="{series_link(sr)}">
                {image(sr["image"], "hosting-row__image")}
                <span class="hosting-row__body">
                  <span class="hosting-row__meta">{icon("repeat", "icon--xs")}Series · {sr["cadence"]}</span>
                  <span class="display hosting-row__title">{sr["title"]}</span>
                  <span class="hosting-row__sub">{when} · {left} sessions left</span>
                </span>
                {icon("arrow-right", "hosting-row__arrow")}
              </a></li>""")
    for e in ev_list:
        rows.append(f"""<li><a class="hosting-row" href="{ev_link(e)}">
                {image(e["image"], "hosting-row__image")}
                <span class="hosting-row__body">
                  <span class="hosting-row__meta">{e["category"]} · {e["weekday"]} {e["month"]} {e["day"]}</span>
                  <span class="display hosting-row__title">{e["title"]}</span>
                  <span class="hosting-row__sub">{e["time"]} · {e["place"]}</span>
                </span>
                {icon("arrow-right", "hosting-row__arrow")}
              </a></li>""")
    return f'<ul class="hosting">{"".join(rows)}</ul>'


def sourced_note(source: str) -> str:
    """What a listing CF Team added from public pages says about itself; nothing for any other."""
    if not source:
        return ""
    return "\n          " + source_note(
        source, text="Listed by CF Team from public pages. Verified means we confirmed it exists from those sources; it isn't an endorsement.",
        correction=href("feedback", "correction"), hint="Name the listing in your note.")


def profile_page(l: dict, *, owner: bool = False, has_owner: bool = True, notice: str = "", source: str = "") -> str:
    sr_list, ev_list = hosted_by(l["id"])
    hosting = len(sr_list) + len(ev_list)
    verified = f'<span class="listing-head__verified">· {icon("badge-check")} Verified</span>' if l["verified"] else ""
    website = (f'<div><dt>{icon("globe")}Website</dt><dd><a class="link" href="https://{l["website"]}" rel="noopener noreferrer" target="_blank">{l["website"].removeprefix("www.")}{icon("external-link", "link__external")}<span class="visually-hidden"> (opens in a new tab)</span></a></dd></div>'
               if l["website"] else "")
    links = "".join(f"""<li><a class="mini-row" href="{listing_link(LS[i])}">
                  {listing_mark(LS[i], "sm")}
                  <span class="mini-row__body"><span class="mini-row__name">{LS[i]["name"]}</span><span class="mini-row__text">{rel} · {LS[i]["kind"]}</span></span>
                </a></li>""" for i, rel in l["links"])
    connected = (f"""<section aria-labelledby="connected-title">
            <h2 class="display section-title section-title--sm" id="connected-title">Connected</h2>
            <ul class="mini-list">{links}</ul>
          </section>""" if links else "")
    focus = "".join(f'<li class="tag tag--outline">{f}</li>' for f in l["focus"])
    # ADR 0061, ADR 0087: the same member owns a Services listing, so the profile links to it.
    also = (f'\n          <p><a class="text-link" href="{href("services")}">Also offers services</a></p>'
            if l["id"] == "okafor" else "")
    message = f'<a class="btn btn--secondary btn--md" href="{href("messages", "direct")}">Message</a>' if has_owner else ""
    actions = (f'<button class="btn btn--secondary btn--md" type="button" data-mock-href="{href("owner-listing-editor")}">Edit listing</button>' if owner
               else f'{follow_button(l, big=True)}\n          {message}')
    return f"""    <div class="container page--detail">
      <a class="back-link" href="{href("directory")}">{icon("arrow-left")} Directory</a>
      <header class="listing-head">
        <div class="listing-head__who">
          {listing_mark(l, "xl")}
          <div class="listing-head__body">
            <p class="eyebrow listing-head__kind">{l["kind"]}{verified}</p>
            <h1 class="display detail-title listing-head__name">{l["name"]}</h1>
            <p class="subtitle">{l["tagline"]}</p>
          </div>
        </div>
        <div class="listing-head__actions">
          {actions}
        </div>
      </header>{notice}
      <div class="split split--detail">
        <div>
          <section aria-labelledby="hosting-title">
            <h2 class="display section-title" id="hosting-title">Hosting{f' <span class="section-title__count section-title__count--muted">{hosting}</span>' if hosting else ''}</h2>
            {hosting_rows(l)}
          </section>
          <section class="block-section" aria-labelledby="about-title">
            <h2 class="display section-title" id="about-title">About</h2>
            <p class="prose lead">{l["about"]}</p>
            <ul class="tag-list">{focus}</ul>
          </section>
        </div>
        <aside class="aside-stack aside-stack--tight sticky-aside" aria-label="About this listing">
          <dl class="spec-list">
            <div><dt>{icon("map-pin")}Area</dt><dd>{l["area"]}</dd></div>
            {website}
            <div><dt>Followers</dt><dd>{l["followers"]:,}</dd></div>
            <div><dt>On Christian Fitness</dt><dd>{l["since"]}</dd></div>
          </dl>{also}{sourced_note(source)}
          {connected}
        </aside>
      </div>
    </div>"""


s = screen("listing-profile", "page", "Listing profile", route="/directory/:id", source=SRC + "Listing Profile (oR6CsZL1vhGPQiDNwDDXGr)",
           not_applicable={"empty": "One listing, not a collection; a listing that hosts nothing is the unverified state, and a missing listing is the not-found page."})


@s("default", "Lakeshore Runners Fellowship, an organization Grace follows: what it hosts (a series), about, focus, area, website, followers and connected listings.")
def _():
    return member_shell("directory", profile_page(LS["lakeshore-runners"]))


@s("no-owner", "A staff-managed listing with no owner: Message is hidden and the website remains available.")
def _():
    body = member_shell("directory", profile_page(LS["lakeshore-runners"], has_owner=False))
    return "\n".join(line.rstrip() for line in body.split("\n"))


@s("person", "Danielle Okafor, an instructor: a round photo instead of a squared mark; she hosts the Saturday Park Bootcamp series.")
def _():
    return member_shell("directory", profile_page(LS["okafor"]))


@s("one-off", "Christian Fitness, hosting a one-off event (the Easter Sunrise 5K) and not yet followed: the primary Follow button.")
def _():
    return member_shell("directory", profile_page(LS["cf-team"]))


@s("sourced", "A listing CF Team added from public pages, with a long source host that wraps: the Verified mark and what it means, the source and a way to ask for a correction or removal. No owner, so no Message.")
def _():
    return member_shell("directory", profile_page(LS["lakeshore-runners"], has_owner=False,
                                                  source="lakeshore-runners-community-running-fellowship.example"))


@s("unverified", "Northline Athletic, a company that is not verified and hosts nothing: no Verified mark, and the Hosting section says so.")
def _():
    return member_shell("directory", profile_page(LS["northline"]))


@s("message-failed", "Danielle Okafor after Message could not open the conversation (a refusal or no connection): a generic alert under the head; the profile stays as it was.")
def _():
    alert = form_alert("We couldn't open this conversation", "Try again in a moment.")
    indented = "".join("\n      " + line for line in alert.split("\n"))
    return member_shell("directory", profile_page(LS["okafor"], notice=indented))


@s("owner", "Eastside Ladies Who Lift, seen by the member who claimed it: Edit listing replaces Follow and Message and opens the listing editor.")
def _():
    return member_shell("directory", profile_page(EASTSIDE, owner=True))


@s("loading", "Listing loading: the mark, name, hosting rows and facts as skeletons.")
def _():
    body = f"""    <div class="container page--detail">
      <a class="back-link" href="{href("directory")}">{icon("arrow-left")} Directory</a>
      <header class="listing-head">
        <div class="listing-head__who"><span class="skeleton skeleton--avatar-profile skeleton--mark-xl"></span>
          <div class="listing-head__body skeleton-stack"><span class="skeleton skeleton--text-sm w-20"></span><h1 class="visually-hidden">Loading listing</h1>
          <span class="skeleton skeleton--title-lg"></span><span class="skeleton skeleton--text w-55"></span></div></div>
      </header>
      <div class="split split--detail">
        <div class="skeleton-stack"><span class="skeleton skeleton--title w-20"></span><span class="skeleton skeleton--block skeleton--tile"></span>
          <span class="skeleton skeleton--text w-90"></span><span class="skeleton skeleton--text w-80"></span></div>
        <div class="skeleton-stack"><span class="skeleton skeleton--text w-80"></span><span class="skeleton skeleton--text w-80"></span><span class="skeleton skeleton--text w-80"></span></div>
      </div>
    </div>"""
    return member_shell("directory", loading_region("Loading listing", body))


@s("error", "Listing failed to load: back link stays; retry or return to the directory.")
def _():
    body = f"""    <div class="container page--detail">
      <a class="back-link" href="{href("directory")}">{icon("arrow-left")} Directory</a>
      <h1 class="visually-hidden">Listing</h1>
      {error_block("This listing didn't load", "We couldn't load this profile. Check your connection and try again.", retry="default.html", back=("Directory", href("directory")), ref="CF-L3P6")}
    </div>"""
    return member_shell("directory", body)
