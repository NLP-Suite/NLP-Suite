// The offline copy only (DOCS_SITE_OFFLINE=1, the hash router): a page opened at a section, index.html#/page#section,
// opened at its top, in Safari and Chrome alike; scroll to the section once the page is drawn.
function scrollToSection(hash) {
  const id = decodeURIComponent((hash || '').replace(/^#/, ''));
  if (!id) return;
  let tries = 0;
  const go = () => {
    const el = document.getElementById(id);
    if (el) el.scrollIntoView();
    else if (tries++ < 20) setTimeout(go, 50);
  };
  setTimeout(go, 0);
}

export function onRouteDidUpdate({location, previousLocation}) {
  if (!previousLocation || location.pathname !== previousLocation.pathname || location.hash !== previousLocation.hash) {
    scrollToSection(location.hash);
  }
}
