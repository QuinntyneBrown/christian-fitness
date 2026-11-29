import {
  MAIN_TOPICS,
  mainTopicOf,
  POPULAR_TOPICS,
  TOPICS,
  topicHref,
  topicOf,
  topicTabs,
} from './topics';

// L2-087: the one case table both stacks read (ADR 0126). Slug, name, main topic, description,
// in the order the topics show.
const TABLE: [string, string, string | null, string][] = [
  [
    'training',
    'Training',
    null,
    'Plans, form and honest advice for moving well, whatever you’re training for.',
  ],
  [
    'running',
    'Running',
    'training',
    'From your first 5K to the Toronto Half, with a church team behind you.',
  ],
  ['strength', 'Strength', 'training', 'Lifting without the shame: the basics, done well.'],
  [
    'workouts',
    'Workouts',
    'training',
    'Bootcamps, classes and sessions you can do in the living room.',
  ],
  [
    'recovery',
    'Recovery',
    'training',
    'Sleep, rest days and the training that happens when you stop.',
  ],
  [
    'nutrition',
    'Nutrition',
    null,
    'Eating to train, cooking for a crowd, and fasting without falling over.',
  ],
  [
    'meal-prep',
    'Meal Prep',
    'nutrition',
    'Batch cooking for families, shift workers and church kitchens.',
  ],
  [
    'fasting',
    'Fasting',
    'nutrition',
    'Lent, Ramadan-season neighbours and personal fasts, done safely.',
  ],
  ['faith-body', 'Faith & Body', null, 'Where scripture, rest and the body we were given meet.'],
  [
    'sabbath-rest',
    'Sabbath & Rest',
    'faith-body',
    'Six days and one: what rest looks like for people who train.',
  ],
  [
    'devotions',
    'Devotions',
    'faith-body',
    'Scripture and prayer that fit inside a run, a walk or a warm-up.',
  ],
  [
    'mental-health',
    'Mental Health',
    'faith-body',
    'Movement, community and getting help when you need it.',
  ],
  [
    'life-stages',
    'Life Stages',
    null,
    'Fitness for the season you’re in, from the school run to retirement.',
  ],
  ['women', 'Women', 'life-stages', 'Strength, sport and community for women of faith.'],
  ['men', 'Men', 'life-stages', 'Training, friendship and the conversations men skip.'],
  [
    'families',
    'Families & Kids',
    'life-stages',
    'Getting the whole household moving, without a fight.',
  ],
  ['seniors', 'Seniors', 'life-stages', 'Walking groups, balance and staying strong past 65.'],
  [
    'community',
    'Community',
    null,
    'Churches, leagues and neighbours who train together across the GTA.',
  ],
  [
    'church-sports',
    'Church Sports',
    'community',
    'Leagues, gyms and sports ministries run out of GTA churches.',
  ],
  ['events', 'Events', 'community', 'Race reports, sign-up news and what’s coming up this season.'],
  [
    'pros',
    'Pros',
    null,
    'Meet the coaches, trainers and therapists in the directory, and how we vet them.',
  ],
  [
    'tech-gear',
    'Tech & Gear',
    null,
    'The apps, watches and equipment worth your money, and where to give away what isn’t.',
  ],
  ['apps', 'Fitness Apps', 'tech-gear', 'Tested apps for training, tracking and prayer.'],
  ['gear', 'Gear', 'tech-gear', 'Equipment reviews and the CF gear swap.'],
];

describe('the topic catalogue', () => {
  it('lists the topics with their names, slugs, main topics, descriptions and order', () => {
    expect(TOPICS.map((t) => [t.slug, t.name, t.parent, t.description])).toEqual(TABLE);
  });

  it('holds seven main topics over 17 sub-topics, and Pros has none', () => {
    expect(MAIN_TOPICS.map((t) => [t.slug, t.subtopics.map((s) => s.slug)])).toEqual([
      ['training', ['running', 'strength', 'workouts', 'recovery']],
      ['nutrition', ['meal-prep', 'fasting']],
      ['faith-body', ['sabbath-rest', 'devotions', 'mental-health']],
      ['life-stages', ['women', 'men', 'families', 'seniors']],
      ['community', ['church-sports', 'events']],
      ['pros', []],
      ['tech-gear', ['apps', 'gear']],
    ]);
  });

  it('lists the popular topics in order', () => {
    expect(POPULAR_TOPICS.map((t) => t.name)).toEqual([
      'Running',
      'Strength',
      'Workouts',
      'Meal Prep',
      'Fasting',
      'Mental Health',
      'Church Sports',
      'Events',
    ]);
  });

  it.each([
    ['strength', 'training'],
    ['training', 'training'],
    ['events', 'community'],
    ['pros', 'pros'],
    ['nope', null],
    [null, null],
  ])('finds the main topic that is or holds %j', (slug, main) => {
    expect(mainTopicOf(slug)?.slug ?? null).toBe(main);
  });

  it.each(['nope', '', 'Training', 'faith-and-body'])('knows no topic %j', (slug) => {
    expect(topicOf(slug)).toBeNull();
  });

  it('addresses a topic by its slug', () => {
    expect(topicHref('meal-prep')).toBe('/topics/meal-prep');
  });
});

describe('topicTabs', () => {
  it('lists "All <main topic>" and each sub-topic, the page marked current', () => {
    expect(topicTabs('strength').map((t) => [t.label, t.href, t.current])).toEqual([
      ['All Training', '/topics/training', false],
      ['Running', '/topics/running', false],
      ['Strength', '/topics/strength', true],
      ['Workouts', '/topics/workouts', false],
      ['Recovery', '/topics/recovery', false],
    ]);
    expect(topicTabs('nutrition')[0].current).toBe(true);
  });

  it.each(['pros', 'nope'])('has none for %j', (slug) => {
    expect(topicTabs(slug)).toEqual([]);
  });
});
