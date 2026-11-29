import { TopicMenuStore } from './topic-menu-store';

// L2-088 AC5, AC6: the branches the reader opened.
describe('TopicMenuStore', () => {
  const openOf = (store: TopicMenuStore) => [...store.open()].sort();

  it('starts with every main topic closed', () => {
    expect(openOf(new TopicMenuStore())).toEqual([]);
  });

  it('opens and closes a branch', () => {
    const store = new TopicMenuStore();
    store.toggle('nutrition');
    expect(openOf(store)).toEqual(['nutrition']);
    store.toggle('nutrition');
    expect(openOf(store)).toEqual([]);
  });

  it.each([
    ['strength', ['training']],
    ['community', ['community']],
    ['events', ['community']],
    ['pros', []],
    ['nope', []],
    [null, []],
  ])('opens the branch of the page topic %j', (slug, open) => {
    const store = new TopicMenuStore();
    store.showPage(slug);
    expect(openOf(store)).toEqual(open);
  });

  it('leaves the other branches as the reader set them', () => {
    const store = new TopicMenuStore();
    store.toggle('nutrition');
    store.showPage('strength');
    expect(openOf(store)).toEqual(['nutrition', 'training']);
    store.toggle('training');
    store.showPage('apps');
    expect(openOf(store)).toEqual(['nutrition', 'tech-gear']);
  });

  it('keeps no slug that is not a branch', () => {
    const store = new TopicMenuStore();
    store.toggle('pros');
    store.toggle('nope');
    store.toggle('strength');
    expect(openOf(store)).toEqual([]);
  });
});
