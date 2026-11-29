import { booleanAttribute, Component, input, output } from '@angular/core';

let nextId = 0;

/**
 * The design system's drawer (docs/design-system/components/drawer.html): the presentation a CDK
 * Dialog renders for longer editing beside a list, never a hand-rolled panel. It draws the scrim
 * and a full-height panel against the right edge (full width below 512 px), the title, "Close", a
 * scrolling body that holds the form and a footer of actions projected through `[slot=foot]`. The
 * CDK Dialog's container owns `role="dialog"`, `aria-modal`, the focus trap, Escape and focus
 * return; its opener passes `titleId` as the config's `ariaLabelledBy` (ADR 0017). "Close" and the
 * scrim emit `closed`. Words are rendered as text.
 *
 * `side="start"` is `drawer--start`, the topic menu's flyout from the left: with no heading, its
 * head holds the brand projected through `[slot=brand]`, and `flush` takes the body's padding away.
 */
@Component({
  selector: 'cf-drawer',
  templateUrl: './drawer.html',
  styleUrl: './drawer.scss',
})
export class Drawer {
  /** "New event" or "Edit event"; none where the head holds a brand instead. */
  readonly heading = input<string>();
  readonly titleId = input(`cf-drawer-title-${nextId++}`);
  readonly closeLabel = input('Close');
  readonly side = input<'start' | 'end'>('end');
  readonly flush = input(false, { transform: booleanAttribute });

  readonly closed = output<void>();
}
