/* Lit les fichiers de data/ et garde la progression sur le téléphone. */
(() => {
  const KEY = 'culture-progression';
  const get = async u => { const r = await fetch(u, { cache: 'no-cache' }); if (!r.ok) throw Error(u); return r.json(); };
  let idx;
  const index = () => idx ??= get('data/index.json');
  const collection = c => {
    let max = Infinity;
    const api = {
      orderBy: () => api,
      limit: n => { max = n; return api; },
      onSnapshot: async (ok, ko) => {
        try {
          let ids = (await index())[c] || [];
          if (c === 'editions') ids = [...ids].reverse().slice(0, 14);
          const docs = await Promise.all(ids.slice(0, max).map(async id => { try { const d = await get(`data/${c}/${id}.json`); return { id, data: () => d }; } catch { return null; } }));
          ok({ docs: docs.filter(Boolean) });
        } catch (e) { ko?.(e); }
      }
    };
    return api;
  };
  const doc = () => ({
    onSnapshot: ok => { let d = null; try { d = JSON.parse(localStorage.getItem(KEY)); } catch {} ok({ exists: !!d, metadata: { fromCache: false }, data: () => d }); },
    set: async d => { localStorage.setItem(KEY, JSON.stringify(d)); }
  });
  window.claude = { use: async () => ({ collection, doc }) };
  navigator.storage?.persist?.().catch(() => {});
  if ('serviceWorker' in navigator) navigator.serviceWorker.register('sw.js').catch(() => {});
})();
