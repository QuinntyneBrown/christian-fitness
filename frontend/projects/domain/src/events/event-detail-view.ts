import type { EventDetailDto, ExternalEventDto } from '@cf/api';
import { type WebsiteLink, websiteLinkOf } from '../directory/listing-profile-view';
import { attendeeLabelOf } from './attendee-label';
import { CATEGORY_LABELS, eventImageSrc, priceOf } from './event-card-view';
import { EVENT_TIME_ZONE } from './event-when';
import { externalPriceOf } from './external-event';

/** What the event detail screen shows of an event, worded for the member (ADR 0031). */
export interface EventDetailView {
  imageSrc: string;
  /** "Workout". */
  type: string;
  heading: string;
  /** "Sat, Apr 25". */
  day: string;
  /** "8:00 AM". */
  time: string;
  place: string;
  area: string;
  summary: string;
  /** "Free" or "$10". */
  price: string;
  /** "12 of 50 spots left", never below 0. */
  spots: string;
  /** "38 going". */
  going: string;
  /** No place is left and the member holds none: the page says "This event is full" (ADR 0033). */
  full: boolean;
  /** The member holds a place (ADR 0032). */
  registered: boolean;
  /** How to pay, for a reserved place of a paid event; otherwise none. */
  payNote: string | null;
  /** The names the avatar stack pictures, five at most (L2-065 AC4). */
  attendees: string[];
  /** "Michael, Danielle and 140 others"; none when nobody is named, and then no stack shows. */
  attendeeLabel: string | null;
  /**
   * Another organizer's event (journey 37): then `price` is in their words and there are no spots,
   * going count, attendees or registration. Null for one Christian Fitness runs.
   */
  external: ExternalEventView | null;
}

/** What the sign-up card says of another organizer's event. */
export interface ExternalEventView {
  organizedBy: string;
  /** Whether they publish a price; without one the card says to see them, in smaller type. */
  priced: boolean;
  /** Where to sign up, or none when the address may not be linked. */
  signUp: WebsiteLink | null;
  source: WebsiteLink | null;
}

const PAY_NOTE =
  'Your spot is reserved. Pay the Christian Fitness team at the event; online payment is not available yet.';

// Made once on first use, not at import: the formatter is costly to create.
let parts: Intl.DateTimeFormat | undefined;

/** The event as its detail screen shows it, in Toronto time whatever the browser's zone. */
export function eventDetailViewOf(event: EventDetailDto): EventDetailView {
  parts ??= new Intl.DateTimeFormat('en-US', {
    timeZone: EVENT_TIME_ZONE,
    weekday: 'short',
    month: 'short',
    day: 'numeric',
    hour: 'numeric',
    minute: '2-digit',
  });
  const at = Object.fromEntries(
    parts.formatToParts(new Date(event.startsAt)).map((part) => [part.type, part.value]),
  );
  const left = Math.max(event.capacity - event.going, 0);
  const view: EventDetailView = {
    imageSrc: eventImageSrc(event),
    type: CATEGORY_LABELS[event.category],
    heading: event.title,
    day: `${at['weekday']}, ${at['month']} ${at['day']}`,
    time: `${at['hour']}:${at['minute']} ${at['dayPeriod']}`,
    place: event.place,
    area: event.area,
    summary: event.summary,
    price: priceOf(event.priceCents),
    spots: `${left} of ${event.capacity} spots left`,
    going: `${event.going} going`,
    full: event.registration === null && left === 0,
    registered: event.registration !== null,
    payNote: event.registration === 'reserved' ? PAY_NOTE : null,
    attendees: event.attendees,
    attendeeLabel: attendeeLabelOf(event.attendees, event.going),
    external: null,
  };
  return event.external ? otherOrganizersView(view, event.external, event.host.name) : view;
}

/** The view with everything of ours taken out: their price, their sign-up and their source. */
function otherOrganizersView(
  view: EventDetailView,
  external: ExternalEventDto,
  organizer: string,
): EventDetailView {
  return {
    ...view,
    price: externalPriceOf(external),
    spots: '',
    going: '',
    full: false,
    registered: false,
    payNote: null,
    attendees: [],
    attendeeLabel: null,
    external: {
      organizedBy: `Organized by ${organizer}. Christian Fitness doesn't run this event: sign up, pay and check the details with them.`,
      priced: external.price !== null,
      signUp: websiteLinkOf(external.signUpUrl),
      source: websiteLinkOf(external.sourceUrl),
    },
  };
}
