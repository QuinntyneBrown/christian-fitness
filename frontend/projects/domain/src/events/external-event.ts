import type { ExternalEventDto } from '@cf/api';

/** What stands for the price when another organizer publishes none (journey 37). */
export const SEE_ORGANIZER_FOR_PRICE = 'See organizer for price';

/** Another organizer's price in their own words; never "Free" or an amount of ours. */
export function externalPriceOf(external: ExternalEventDto): string {
  return external.price ?? SEE_ORGANIZER_FOR_PRICE;
}
