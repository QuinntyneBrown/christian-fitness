"""Public topic pages and the topic menu drawer.
Layout and copy follow the Magic Patterns frame Topic Landing and shared/cf/SiteShell.tsx."""
from __future__ import annotations

from cf_data import HUBS, NEWSLETTER, TOPIC_LABEL, stories_for, topic_of
from cf_ui import (CUR, error_block, href, icon, image, loading_region, lockup, member_shell, note, public_shell, screen,
                   topic_href, topic_menu)
from screens_member import SRC, feed_end, landing, river, search_panel, story_link, top_stories, STORIES

TAGLINE = {i: tag for hid, _, htag, kids in HUBS for i, tag in [(hid, htag)] + [(k[0], k[2]) for k in kids]}


def hub_of(topic: str):
    return next(h for h in HUBS if h[0] == topic or any(k[0] == topic for k in h[3]))


# ===========================================================================
# Topic page
# ===========================================================================
def topic_head(topic: str) -> str:
    hid, hlabel, _, kids = hub_of(topic)
    parent = (f'<a class="topic-head__parent" href="{topic_href(hid)}">{hlabel} {icon("chevron-right")}</a>'
              if topic != hid else "")
    tabs = ""
    if kids:
        links = [(hid, f"All {hlabel}")] + [(k[0], k[1]) for k in kids]
        tabs = (f'<nav class="section-nav topic-head__tabs" aria-label="{hlabel} topics">' + "".join(
            f'<a class="section-nav__link" href="{topic_href(i)}"{CUR if i == topic else ""}>{label}</a>' for i, label in links)
            + "</nav>")
    return f"""<div class="topic-head{'' if kids else ' topic-head--plain'}">
      <div class="topic-head__inner">
        {parent}
        <h1 class="display topic-head__title">{TOPIC_LABEL[topic]}</h1>
        <p class="topic-head__tagline">{TAGLINE[topic]}</p>
        {tabs}
      </div>
    </div>"""


def topic_cards(items: list) -> str:
    lead, stack = items[0], items[1:4]
    dek = f'<p class="story-lead__dek">{lead["dek"]}</p>' if lead.get("dek") else ""
    heads = "".join(f"""<li class="headline">
            <div class="headline__body">
              <p class="story__section">{topic_of(x)}</p>
              <h3 class="headline__title"><a class="story-link" href="{story_link(x)}">{x["title"]}</a></h3>
              <p class="story__meta">{x["author"]} · {x["ago"]}</p>
            </div>
            {image(x["image"], "headline__image")}
          </li>""" for x in stack)
    return f"""<section class="top-stories" aria-label="Top stories">
        <article class="story-lead">
          {image(lead["image"], "story-lead__image")}
          <p class="story__section story-lead__section">{topic_of(lead)}</p>
          <h2 class="story-lead__title"><a class="story-link" href="{story_link(lead)}">{lead["title"]}</a></h2>
          {dek}
          <p class="story__meta story-lead__meta"><strong>{lead["author"]}</strong> · {lead["ago"]}</p>
        </article>
        {f'<ul class="headline-list">{heads}</ul>' if heads else ''}
      </section>"""


def topic_river(items: list) -> str:
    rows = "".join(f"""<li class="story-row">
              <div class="story-row__body">
                <p class="story__section">{topic_of(x)} <span class="story__ago">· {x["ago"]}</span></p>
                <h3 class="story-row__title"><a class="story-link" href="{story_link(x)}">{x["title"]}</a></h3>
                {f'<p class="story-row__dek">{x["dek"]}</p>' if x.get("dek") else ""}
                <p class="story__meta">{x["author"]}</p>
              </div>
              {image(x["image"], "story-row__image")}
            </li>""" for x in items)
    return f'<ul class="river__list">{rows}</ul>'


def explore(current_hub: str) -> str:
    rows = "".join(f'<li><a class="topic-explore__link" href="{topic_href(h[0])}"><span class="topic-explore__body">'
                   f'<span class="topic-explore__name">{h[1]}</span><span class="topic-explore__tagline">{h[2]}</span></span>'
                   f'{icon("arrow-right", "icon--md topic-explore__arrow")}</a></li>' for h in HUBS if h[0] != current_hub)
    return f'<h2 class="display river__title">Keep exploring</h2><ul class="topic-explore">{rows}</ul>'


def topic_rail(topic: str, *, member: bool = False) -> str:
    label = TOPIC_LABEL[topic]
    join = "" if member else f"""<div class="join-card">
          <p class="display join-card__title">Train with us</p>
          <p class="join-card__text">Join for events, groups and pros who share your faith.</p>
          <a class="btn btn--inverse" href="{href("join")}">Join free {icon("arrow-right")}</a>
        </div>
        """
    return f"""<aside class="rail" aria-label="{"Follow" if member else "Join and follow"}">
        {join}<section class="newsletter-box" aria-labelledby="rail-follow">
          <h2 class="display newsletter-box__title" id="rail-follow">Follow {label}</h2>
          <p class="newsletter-box__text">New {label.lower()} stories in your reader, or in Saturday’s {NEWSLETTER["name"].replace("The ", "")}.</p>
          <div class="newsletter-box__actions">
            <a class="btn btn--primary btn--sm" href="{href("subscribe")}">Get the newsletter</a>
            <a class="btn btn--secondary btn--sm" href="{href("subscribe", "default", "rss")}">{icon("rss")} RSS</a>
          </div>
        </section>
      </aside>"""


def shell(content: str, topic: str, *, member: bool = False, search: str = "", **kw) -> str:
    """A member keeps their own header and tab bar under which the topic row sits (L2-008)."""
    if member:
        return member_shell("", content, topic=topic, search=search, **kw)
    return public_shell(content, topic, search=search, **kw)


def topic_page(topic: str, *, member: bool = False, search: str = "", paging: str = "") -> str:
    hid, hlabel, _, _ = hub_of(topic)
    items = stories_for(topic)
    rest = items[4:]
    # A narrow topic borrows from its hub so the page never runs dry.
    borrowed = ([x for x in stories_for(hid) if x not in items][:4] if topic != hid and len(items) < 4 else [])
    parts = []
    if rest:
        end = feed_end(paging, "That's the latest 60 stories.") if paging else ""
        parts.append(f'<h2 class="display river__title">More in {TOPIC_LABEL[topic]}</h2>{topic_river(rest)}{end}')
    if borrowed:
        parts.append(f'<div class="topic-row__head topic-row__head--plain"><h2 class="display river__title">From {hlabel}</h2>'
                     f'<a class="topic-row__all" href="{topic_href(hid)}">All {hlabel} {icon("arrow-right")}</a></div>{topic_river(borrowed)}')
    if not parts:
        parts.append(explore(hid))
    return shell(f"""    {topic_head(topic)}
    {topic_cards(items)}
    <div class="news">
      <div class="river">
        {"".join(parts)}
      </div>
      {topic_rail(topic, member=member)}
    </div>""", topic, member=member, search=search)


s = screen("topic-landing", "page", "Topic page", route="/topics/:slug", source=SRC + "Topic Landing (9RZxErzMQAF27MRHzZeGFS)",
           group="Public", requirements=["L2-008", "L2-087", "L2-088", "L2-089", "L2-090"])


@s("default", "A hub's page, Training: title, one line, tabs for its sub-topics, a lead story with three headlines, more stories, and a rail to join or follow the topic. The topic menu has Training open and current.")
def _():
    return topic_page("training") + note(
        "One mock stands for every hub: menu and masthead links to a hub open this page.", "top: 8rem; right: 1rem;")


@s("subtopic", "A sub-topic, Strength: a link up to Training, its tab and its masthead link current. With fewer than four stories it borrows four more under From Training.")
def _():
    return topic_page("strength") + note(
        "One mock stands for every sub-topic: menu and masthead links to a sub-topic open this page.", "top: 8rem; right: 1rem;")


@s("few-stories", "A hub with no sub-topics and two stories, Pros: no tabs; under the top stories, Keep exploring lists the other hubs.")
def _():
    return topic_page("pros")


@s("loading", "Derived: the topic's stories are loading: masthead, menu and the topic's title are there; stories show as skeletons.")
def _():
    row = ('<li class="story-row"><div class="story-row__body skeleton-stack"><span class="skeleton skeleton--text-sm w-30"></span>'
           '<span class="skeleton skeleton--title"></span><span class="skeleton skeleton--text w-80"></span></div>'
           '<span class="skeleton skeleton--tile"></span></li>')
    lead = ('<div class="top-stories"><div class="story-lead skeleton-stack"><span class="skeleton skeleton--block skeleton--image-16x9"></span>'
            '<span class="skeleton skeleton--text-sm w-20"></span><span class="skeleton skeleton--title-lg"></span>'
            '<span class="skeleton skeleton--text-sm w-30"></span></div></div>')
    body = loading_region("Loading Training stories", f'{lead}<div class="news"><div class="river"><ul class="river__list">{row * 3}</ul></div></div>')
    return public_shell(topic_head("training") + body, "training")


@s("empty", "No story is filed under the topic yet (Recovery with none): the page says so and offers the other hubs.")
def _():
    return public_shell(topic_head("recovery") + f"""<div class="news news--flush"><div class="river">
        <p class="river__empty">Nothing in Recovery yet. Our editors are working on it.</p>
        {explore("training")}
      </div></div>""", "recovery")


@s("error", "Derived: the topic's stories failed to load: retry, or go back to the latest stories; the menu, popular topics and search still work.")
def _():
    return public_shell(topic_head("training") + '<div class="news news--flush"><div class="river">' + load_error()
                        + "</div></div>", "training")


def load_error(*, member: bool = False) -> str:
    # A member's / is Home, so their error offers only Try again (L2-089 AC9).
    return error_block("These stories didn't load", "We couldn't reach Christian Fitness. Check your connection and try again.",
                       retry="member.html" if member else "default.html",
                       back=None if member else ("Latest stories", href("landing")), ref="CF-M3R8")


def paging_state(paging: str) -> str:
    return topic_page("training", paging=paging)


@s("more-stories", "More in Training shows its first 12 stories; \"More stories\" loads the next 12 (L2-089 AC3).")
def _():
    return paging_state("more") + note("12 stories under More in Training, then More stories: 12 more each time, up to 60.",
                                       "top: 8rem; right: 1rem;")


@s("more-stories-loading", "Derived: the next 12 are on their way, a spinner under the stories; the button is gone until they arrive.")
def _():
    return paging_state("loading")


@s("more-stories-failed", "Derived: the next 12 did not load: the stories stay, with Try again under them.")
def _():
    return paging_state("failed")


@s("river-capped", "Derived: 60 stories under More in Training and more to come: the list stops with a note.")
def _():
    return paging_state("capped")


@s("member", "Derived: a signed-in member on Strength: their header and tab bar stay, with Menu, the popular topics and search in a row under the header. From 1280px the topic menu, without Latest stories, is the left column. No join card.")
def _():
    return topic_page("strength", member=True) + note(
        "Topic links open the visitor's topic mocks: one member mock stands for every topic page.", "top: 9rem; right: 1rem;")


@s("member-search", "Derived: a member has searched for \"run\": the same panel as a visitor's, under the topic row.")
def _():
    return topic_page("strength", member=True, search=search_panel("run", close="member.html", member=True))


@s("member-error", "Derived: a member's topic stories failed to load: Try again only, with no Latest stories link; the menu, popular topics and search still work.")
def _():
    return shell(topic_head("training") + '<div class="news news--flush"><div class="river">' + load_error(member=True)
                 + "</div></div>", "training", member=True)


# ===========================================================================
# Topic menu drawer
# ===========================================================================
def menu_drawer(current: str, behind: str, close: str, *, member: bool = False) -> str:
    return behind + f"""
<div class="scrim" data-mock-href="{close}"></div>
<div class="drawer drawer--start" role="dialog" aria-modal="true" aria-label="All topics" data-escape-href="{close}">
  <div class="drawer__head drawer__head--brand">
    {lockup(href("home" if member else "landing"))}
    <button class="icon-button" type="button" aria-label="Close menu" data-mock-href="{close}" autofocus>{icon("x", "icon--md")}</button>
  </div>
  <div class="drawer__body drawer__body--flush">
    {topic_menu(current, uid="drawer", member=member)}
  </div>
</div>""" + note(
        "Below 1280px only: from 1280px the same menu is a fixed left column and the Menu button is hidden. "
        "Modal: focus starts on Close, stays inside, and returns to Open menu. Escape or the scrim closes. "
        "Slides in over --duration-slow; no movement with reduced motion.", "bottom: 4rem; right: 1rem;")


def _behind_landing() -> str:
    page = landing(top_stories(), river(STORIES[5:], "The latest"))
    return f'<div inert aria-hidden="true">{page}</div>'


s = screen("topic-menu", "dialog", "Topic menu", opens_from="landing", source=SRC + "shared/cf/SiteShell.tsx (drawer)",
           group="Public", requirements=["L2-008", "L2-088"],
           not_applicable={"busy": "Navigation only: nothing is submitted.", "invalid": "There is no input."})


@s("default", "Open menu pressed on the front page: the menu flies out from the left over a scrim. Latest stories is current and every hub is closed.")
def _():
    return menu_drawer("latest", _behind_landing(), href("landing"))


@s("topic-open", "Open menu pressed on the Strength page: Training is already open and Strength is current.")
def _():
    return menu_drawer("strength", f'<div inert aria-hidden="true">{topic_page("strength").split("<p class=\"mock-note\"")[0]}</div>',
                       href("topic-landing", "subtopic"))


@s("member", "Open menu pressed by a signed-in member on the Strength page: the same flyout without Latest stories; the lockup leads to Home.")
def _():
    behind = topic_page("strength", member=True)
    return menu_drawer("strength", f'<div inert aria-hidden="true">{behind}</div>', href("topic-landing", "member"), member=True)
