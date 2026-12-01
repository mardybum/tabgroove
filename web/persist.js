// Keeps the LMMS home (settings in ~/.lmmsrc.xml, projects/samples in ~/Documents/lmms) in IndexedDB.
// Mounted and filled before main() runs; written back every few seconds and when the page is hidden.
globalThis.lmmsPersist = { state: 'init', syncs: 0, error: null };
globalThis.lmmsPersistPreRun = (M) => {
  globalThis.lmmsModule = M;   // handle for the page and its tests
  const st = globalThis.lmmsPersist, home = '/home/web_user';
  try {
    M.FS.mkdirTree(home);
    const IDBFS = M.IDBFS || (M.FS.filesystems && M.FS.filesystems.IDBFS);
    if (!IDBFS) throw new Error('IDBFS not exported');
    M.FS.mount(IDBFS, {}, home);
  } catch (e) { st.state = 'error'; st.error = String(e); return; }
  M.addRunDependency('lmms-idbfs');
  M.FS.syncfs(true, (err) => {
    if (err) { st.error = String(err); }
    st.state = 'ready';
    M.removeRunDependency('lmms-idbfs');
    let busy = false;
    const flush = () => {
      if (busy) return; busy = true;
      M.FS.syncfs(false, (e) => { busy = false; if (e) st.error = String(e); else st.syncs++; });
    };
    st.flush = flush;
    setInterval(flush, 3000);
    document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'hidden') flush(); });
    addEventListener('pagehide', flush);
  });
};
