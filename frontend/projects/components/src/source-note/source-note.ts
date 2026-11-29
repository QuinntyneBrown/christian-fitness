import { Component, input, output } from '@angular/core';
import { Link } from '../link/link';
import { isPlainClick } from '../link/plain-click';

/**
 * The design system's source note (docs/design-system/components/source-note.html, block
 * `source-note`): where the facts on a page came from. It shows, each only when given, a
 * statement, "Source: <host>" as a link that opens in a new tab, "Ask for a correction or
 * removal" and a hint under them. The screen passes only an address it may link. A plain click on
 * the correction link emits `navigate` with its address, so the screen can route. Words are
 * rendered as text.
 */
@Component({
  selector: 'cf-source-note',
  imports: [Link],
  templateUrl: './source-note.html',
  styleUrl: './source-note.scss',
})
export class SourceNote {
  readonly text = input('');
  readonly sourceHref = input<string | null>(null);
  readonly sourceHost = input('');
  readonly correctionHref = input<string | null>(null);
  readonly hint = input('');
  readonly navigate = output<string>();

  protected follow(event: MouseEvent): void {
    const href = this.correctionHref();
    if (!href || !isPlainClick(event)) return;
    event.preventDefault();
    this.navigate.emit(href);
  }
}
