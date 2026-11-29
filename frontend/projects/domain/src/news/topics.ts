/**
 * The topics stories are filed under, in the order they show (L2-087; ADR 0126). The list is
 * code: the backend's catalogue and this one are held to one case table.
 */
export interface Topic {
  /** The spelling addresses and the API use. */
  slug: string;
  name: string;
  description: string;
  /** The slug of the main topic that holds it; none for a main topic. */
  parent: string | null;
}

/** A main topic with its sub-topics, in order. */
export interface MainTopic extends Topic {
  subtopics: readonly Topic[];
}

type Entry = readonly [slug: string, name: string, description: string];

function main(entry: Entry, ...subtopics: Entry[]): MainTopic {
  const [slug, name, description] = entry;
  return {
    slug,
    name,
    description,
    parent: null,
    subtopics: subtopics.map(([sub, subName, about]) => ({
      slug: sub,
      name: subName,
      description: about,
      parent: slug,
    })),
  };
}

export const MAIN_TOPICS: readonly MainTopic[] = [
  main(
    [
      'training',
      'Training',
      'Plans, form and honest advice for moving well, whatever you’re training for.',
    ],
    [
      'running',
      'Running',
      'From your first 5K to the Toronto Half, with a church team behind you.',
    ],
    ['strength', 'Strength', 'Lifting without the shame: the basics, done well.'],
    ['workouts', 'Workouts', 'Bootcamps, classes and sessions you can do in the living room.'],
    ['recovery', 'Recovery', 'Sleep, rest days and the training that happens when you stop.'],
  ),
  main(
    [
      'nutrition',
      'Nutrition',
      'Eating to train, cooking for a crowd, and fasting without falling over.',
    ],
    ['meal-prep', 'Meal Prep', 'Batch cooking for families, shift workers and church kitchens.'],
    ['fasting', 'Fasting', 'Lent, Ramadan-season neighbours and personal fasts, done safely.'],
  ),
  main(
    ['faith-body', 'Faith & Body', 'Where scripture, rest and the body we were given meet.'],
    [
      'sabbath-rest',
      'Sabbath & Rest',
      'Six days and one: what rest looks like for people who train.',
    ],
    ['devotions', 'Devotions', 'Scripture and prayer that fit inside a run, a walk or a warm-up.'],
    ['mental-health', 'Mental Health', 'Movement, community and getting help when you need it.'],
  ),
  main(
    [
      'life-stages',
      'Life Stages',
      'Fitness for the season you’re in, from the school run to retirement.',
    ],
    ['women', 'Women', 'Strength, sport and community for women of faith.'],
    ['men', 'Men', 'Training, friendship and the conversations men skip.'],
    ['families', 'Families & Kids', 'Getting the whole household moving, without a fight.'],
    ['seniors', 'Seniors', 'Walking groups, balance and staying strong past 65.'],
  ),
  main(
    [
      'community',
      'Community',
      'Churches, leagues and neighbours who train together across the GTA.',
    ],
    [
      'church-sports',
      'Church Sports',
      'Leagues, gyms and sports ministries run out of GTA churches.',
    ],
    ['events', 'Events', 'Race reports, sign-up news and what’s coming up this season.'],
  ),
  main([
    'pros',
    'Pros',
    'Meet the coaches, trainers and therapists in the directory, and how we vet them.',
  ]),
  main(
    [
      'tech-gear',
      'Tech & Gear',
      'The apps, watches and equipment worth your money, and where to give away what isn’t.',
    ],
    ['apps', 'Fitness Apps', 'Tested apps for training, tracking and prayer.'],
    ['gear', 'Gear', 'Equipment reviews and the CF gear swap.'],
  ),
];

/** Every topic: each main topic followed by its sub-topics (L2-087 AC1). */
export const TOPICS: readonly Topic[] = MAIN_TOPICS.flatMap(({ subtopics, ...topic }) => [
  topic,
  ...subtopics,
]);

/** The topic a slug names, or none. */
export function topicOf(slug: string | null): Topic | null {
  return TOPICS.find((topic) => topic.slug === slug) ?? null;
}

/** The main topic that is, or holds, the topic a slug names, or none. */
export function mainTopicOf(slug: string | null): MainTopic | null {
  const topic = topicOf(slug);
  if (!topic) return null;
  const main = topic.parent ?? topic.slug;
  return MAIN_TOPICS.find((candidate) => candidate.slug === main) ?? null;
}

/** The popular topics of the header row, in order (L2-087 AC2). */
export const POPULAR_TOPICS: readonly Topic[] = [
  'running',
  'strength',
  'workouts',
  'meal-prep',
  'fasting',
  'mental-health',
  'church-sports',
  'events',
].map((slug) => topicOf(slug)!);

export function topicHref(slug: string): string {
  return `/topics/${slug}`;
}

/** The topic menu's main topics with their sub-topics, as links, in order (L2-088 AC4). */
export function topicMenuBranches(): {
  slug: string;
  name: string;
  href: string;
  subtopics: { name: string; href: string }[];
}[] {
  return MAIN_TOPICS.map(({ slug, name, subtopics }) => ({
    slug,
    name,
    href: topicHref(slug),
    subtopics: subtopics.map((sub) => ({ name: sub.name, href: topicHref(sub.slug) })),
  }));
}

/**
 * A topic page's tabs: "All <main topic>" and each sub-topic, the page's current; none for a main
 * topic without sub-topics (L2-089 AC1).
 */
export function topicTabs(slug: string): { label: string; href: string; current: boolean }[] {
  const main = mainTopicOf(slug);
  if (!main?.subtopics.length) return [];
  return [{ ...main, name: `All ${main.name}` }, ...main.subtopics].map((topic) => ({
    label: topic.name,
    href: topicHref(topic.slug),
    current: topic.slug === slug,
  }));
}

/** The popular topics as links; the one a page's topic names is current (L2-088 AC1). */
export function popularTopicLinks(
  pageTopic: string | null,
): { label: string; href: string; current: boolean }[] {
  return POPULAR_TOPICS.map(({ slug, name }) => ({
    label: name,
    href: topicHref(slug),
    current: slug === pageTopic,
  }));
}
