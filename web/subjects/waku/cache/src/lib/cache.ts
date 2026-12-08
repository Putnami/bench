import { createCache } from 'waku-cache';
import { memoryStore } from 'waku-cache/stores/memory';

// The app's one cache instance, as the Waku docs show it: waku-cache over its in-memory store,
// in this process. Each entry sets its own TTL; an entry without one stays until it is invalidated.
export const cache = createCache({ store: memoryStore() });
