import { booleanAttribute, Component, input, output } from '@angular/core';
import { Alert } from '../alert/alert';
import { Avatar } from '../avatar/avatar';
import { Button } from '../button/button';
import { Card } from '../card/card';
import { DescriptionList, type DescriptionItem } from '../description-list/description-list';
import { Link } from '../link/link';
import { isPlainClick } from '../link/plain-click';
import { Skeleton } from '../skeleton/skeleton';
import { SourceNote } from '../source-note/source-note';

/** What the card says of a professional listed from their public page (journey 37). */
export interface ServiceSource {
  text: string;
  sourceHref: string | null;
  sourceHost: string;
  correctionHref: string;
  hint: string;
}

/**
 * The selected professional's card beside the Services list (mock `services/selected`, block
 * `service-detail`): a large avatar, the role as an eyebrow, the name as the card's heading, where
 * they work, the about text, a `spec-list` of credentials and rate, the verified line and the
 * contact actions: Request a booking and Message, or Contact alone when the listing publishes a
 * contact link (`hasContactLink`; L2-014; ADR 0000). It emits `requestBooking`, `startMessage` or `openContact` and holds no contact detail; while `busy` the action
 * ignores presses, and a `problem` shows as an alert above it. With a `source` the professional was listed
 * from their public page: the source note stands in place of the verified line and the only action
 * is "Contact on their website". With a `directoryHref` it shows "Also
 * in the directory" (ADR 0061, ADR 0087), whose plain click is passed on as `navigate`. Sticky from LG. With `loading` it is the same card of `cf-skeleton`s. Every text is rendered as text.
 */
@Component({
  selector: 'cf-service-detail',
  imports: [Alert, Avatar, Button, Card, DescriptionList, Link, Skeleton, SourceNote],
  templateUrl: './service-detail.html',
  styleUrl: './service-detail.scss',
})
export class ServiceDetail {
  readonly name = input('');
  readonly role = input('');
  readonly where = input('');
  readonly about = input('');
  readonly credentials = input('');
  readonly price = input('');
  /** The verified line, such as "Verified by Christian Fitness, March 2026". */
  readonly verified = input('');
  readonly loading = input(false, { transform: booleanAttribute });
  /** The listing publishes a contact link, so the action is Contact, not Message. */
  readonly hasContactLink = input(false, { transform: booleanAttribute });
  /** The contact action is working on what was asked. */
  readonly busy = input(false, { transform: booleanAttribute });
  /** What went wrong with the contact action, in a sentence; empty when nothing did. */
  readonly problem = input('');
  /** The professional's directory listing, for "Also in the directory"; empty when there is none. */
  readonly directoryHref = input('');
  /** Set when they were listed from their public page and did not apply; none otherwise. */
  readonly source = input<ServiceSource | null>(null);
  readonly requestBooking = output();
  readonly startMessage = output();
  readonly openContact = output();
  readonly navigate = output<string>();

  protected follow(event: MouseEvent): void {
    if (!isPlainClick(event)) return;
    event.preventDefault();
    this.navigate.emit(this.directoryHref());
  }

  protected facts(): readonly DescriptionItem[] {
    return [
      { term: 'Credentials', detail: this.credentials() },
      { term: 'Rate', detail: this.price() },
    ];
  }
}
