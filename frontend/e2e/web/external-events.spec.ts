import {
  answerEvent,
  answerEvents,
  answerHome,
  BOOTCAMP,
  EXTERNAL_RACE,
  EXTERNAL_RACE_DETAIL,
} from '../fixtures/events';
import { expect, test } from '../fixtures/test';
import { WebEventDetailPage } from '../page-objects/web/event-detail.page';
import { WebEventsPage } from '../page-objects/web/events.page';
import { WebHomePage } from '../page-objects/web/home.page';

// Journey 37, sourced content: an event run by another organizer is shown with their price and a
// sign-up on their own site. Christian Fitness takes no registration for it.
test.describe("Member app, another organizer's event", () => {
  test(
    'the detail names the organizer and sends the member to sign up with them',
    { tag: '@critical' },
    async ({ page, api }) => {
      answerEvent(api, [EXTERNAL_RACE_DETAIL]);
      const detail = new WebEventDetailPage(page);

      await detail.open(EXTERNAL_RACE_DETAIL.id);

      await expect(detail.externalPrice).toHaveText('From $45');
      await expect(detail.organizerLine).toHaveText(
        "Organized by Harbourfront Road Runners. Christian Fitness doesn't run this event: " +
          'sign up, pay and check the details with them.',
      );
      await expect(detail.signUpLink).toHaveAccessibleName(
        'Sign up with the organizer on register.harbourfrontrunners.example (opens in a new tab)',
      );
      await expect(detail.signUpLink).toHaveAttribute(
        'href',
        'https://register.harbourfrontrunners.example/lakeside-10k',
      );
      await expect(detail.signUpLink).toHaveAttribute('target', '_blank');
      await expect(detail.signUpLink).toHaveAttribute('rel', 'noopener noreferrer');
      await expect(detail.destinationNote).toHaveText(
        'Goes to register.harbourfrontrunners.example in a new tab',
      );
      await expect(detail.sourceLink).toHaveAccessibleName(
        'Source: harbourfrontrunners.example (opens in a new tab)',
      );
      await expect(detail.sourceLink).toHaveAttribute(
        'href',
        'https://www.harbourfrontrunners.example/races',
      );
      await expect(detail.sourceLink).toHaveAttribute('target', '_blank');
      await expect(detail.sourceLink).toHaveAttribute('rel', 'noopener noreferrer');
      await expect(detail.externalHostCard).toContainText('Harbourfront Road Runners');
      // The fixture says free, with 7 going and a named attendee: none of it may show.
      await expect(detail.price).toHaveText('From $45');
      await expect(detail.main).not.toContainText(/\bFree\b|spots left|\d+ going|Michael/);
      await expect(detail.registerButton).toHaveCount(0);
      await expect(detail.groupChatLink).toHaveCount(0);
      await expect(detail.cantMakeItButton).toHaveCount(0);
      await expect(detail.attendeeStack).toHaveCount(0);
    },
  );

  test('with no price it says to see the organizer, and an address that is not https is never linked', async ({
    page,
    api,
  }) => {
    answerEvent(api, [
      {
        ...EXTERNAL_RACE_DETAIL,
        external: {
          signUpUrl: 'http://register.harbourfrontrunners.example/',
          sourceUrl: 'javascript:alert(1)',
          price: null,
        },
      },
    ]);
    const detail = new WebEventDetailPage(page);

    await detail.open(EXTERNAL_RACE_DETAIL.id);

    await expect(detail.externalPrice).toHaveText('See organizer for price');
    await expect(detail.organizerLine).toContainText('Harbourfront Road Runners');
    await expect(detail.signUpAside.getByRole('link')).toHaveCount(1); // the host card only
    await expect(detail.destinationNote).toHaveCount(0);
    await expect(detail.registerButton).toHaveCount(0);
  });

  test("an events card shows the organizer's price and no going count or spots", async ({
    page,
    api,
  }) => {
    // Capacity 5 with 5 going would read "0 spots left" on one of our own events.
    answerEvents(api, [
      BOOTCAMP,
      { ...EXTERNAL_RACE, capacity: 5, going: 5 },
      {
        ...EXTERNAL_RACE,
        id: '0190c0de-0000-7000-8000-00000000e0f2',
        external: { ...EXTERNAL_RACE.external!, price: null },
      },
    ]);
    const events = new WebEventsPage(page);

    await events.open();

    await expect(events.cards).toHaveCount(3);
    expect((await events.rows()).map(({ going, end }) => ({ going, end }))).toEqual([
      { going: '38 going', end: '$10' },
      { going: '', end: 'From $45' },
      { going: '', end: 'See organizer for price' },
    ]);
    await expect(events.otherOrganizer).toHaveText(['Another organizer', 'Another organizer']);
  });

  test("Home's suggested rows show the organizer's price, never Free", async ({ page, api }) => {
    await page.clock.setFixedTime('2026-04-15T12:45:00Z');
    answerHome(api, {
      nextEvent: null,
      suggested: [
        EXTERNAL_RACE,
        {
          ...EXTERNAL_RACE,
          id: '0190c0de-0000-7000-8000-00000000e0f2',
          external: { ...EXTERNAL_RACE.external!, price: null },
        },
      ],
    });
    const home = new WebHomePage(page);

    await home.open();

    await expect(home.suggestedRows).toHaveCount(2);
    expect((await home.rows()).map((row) => row.end)).toEqual([
      'From $45',
      'See organizer for price',
    ]);
  });
});
