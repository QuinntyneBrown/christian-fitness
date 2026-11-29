import { Dialog as CdkDialog, DIALOG_DATA, DialogRef } from '@angular/cdk/dialog';
import { Component, inject, type Injector } from '@angular/core';
import { TOPIC_MENU_STATE } from '@cf/api';
import { BrandLockup, Drawer, TopicMenu } from '@cf/components';
import { topicMenuBranches } from '@cf/domain';

/** What the flyout shows of the page that opened it. */
export interface TopicMenuDialogData {
  currentHref: string | null;
  member: boolean;
}

/** What the flyout closes with: the address of the link chosen, or nothing. */
export type TopicMenuDialogResult = string | undefined;

/**
 * The topic menu's flyout (L2-088 AC3; mock `docs/mocks/dialogs/topic-menu/`), a CDK Dialog around
 * the library's `cf-drawer` from the left: the lockup, "Close menu" and the topic menu. "Close
 * menu", the scrim and Escape close it; a chosen link closes it with its address, which the
 * opener then follows.
 */
@Component({
  selector: 'cf-topic-menu-dialog',
  imports: [BrandLockup, Drawer, TopicMenu],
  templateUrl: './topic-menu-dialog.html',
})
export class TopicMenuDialog {
  protected readonly ref: DialogRef<TopicMenuDialogResult, TopicMenuDialog> = inject(DialogRef);
  protected readonly data: TopicMenuDialogData = inject(DIALOG_DATA);
  protected readonly menu = inject(TOPIC_MENU_STATE);
  protected readonly branches = topicMenuBranches();
}

/**
 * Opens the flyout. `injector` is the page's, so the menu keeps the branches the rail has. The
 * drawer draws the scrim, so there is no CDK backdrop; the container is the modal `role="dialog"`
 * named "All topics", traps focus, starts it on "Close menu" and returns it to the opener, and
 * Escape closes it.
 */
export function openTopicMenuDialog(
  injector: Injector,
  data: TopicMenuDialogData,
): DialogRef<TopicMenuDialogResult, TopicMenuDialog> {
  return injector
    .get(CdkDialog)
    .open<TopicMenuDialogResult, TopicMenuDialogData, TopicMenuDialog>(TopicMenuDialog, {
      data,
      injector,
      ariaLabel: 'All topics',
      ariaModal: true,
      width: '100%',
      height: '100%',
      maxWidth: '100%',
      autoFocus: '.drawer__close',
      restoreFocus: true,
      hasBackdrop: false,
    });
}
