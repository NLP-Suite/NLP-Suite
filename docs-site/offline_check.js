// Checks the offline copy of the documentation site (python docs-site/sync.py --offline-build DIR) the way the TIPS
// menus open it: each TIPS_NLP_<name>.html from disk (file://), with the network blocked, in a real browser.
//   node docs-site/offline_check.js <browser executable> <offline dir> <lib/tips_pages.json>
// Needs puppeteer-core (no browser of its own): npm install --no-save puppeteer-core@23 in a folder on NODE_PATH.
// Fails unless every page renders with its images, a link to a section scrolls to it, and a page opened at a
// section (index.html#/<page>#<section>) opens there.
const puppeteer = require('puppeteer-core');
const {pathToFileURL} = require('url');
const fs = require('fs');
const path = require('path');

const [browserPath, dir, mapFile] = process.argv.slice(2);
const pages = JSON.parse(fs.readFileSync(mapFile, 'utf8'));

async function settle(page) {
  await page.waitForSelector('article h1', {timeout: 15000}).catch(() => {});
  await page.evaluate(() => document.querySelectorAll('article img').forEach((i) => (i.loading = 'eager')));
  await page.evaluate(() =>
    Promise.all(
      [...document.querySelectorAll('article img')].map((i) =>
        i.complete
          ? 0
          : new Promise((r) => {
              i.onload = i.onerror = r;
              setTimeout(r, 5000);
            }),
      ),
    ),
  );
}

function sectionPlace(id) {
  const el = document.getElementById(id);
  const atEnd = window.scrollY + window.innerHeight >= document.documentElement.scrollHeight - 2;
  return el ? {top: el.getBoundingClientRect().top, y: window.scrollY, atEnd} : null;
}
const scrolledTo = (s) => s && s.y > 0 && s.top >= -5 && (s.top < 150 || s.atEnd);
const pause = (ms) => new Promise((res) => setTimeout(res, ms));

(async () => {
  const browser = await puppeteer.launch({executablePath: browserPath, headless: true, args: ['--no-first-run']});
  const page = await browser.newPage();
  await page.setViewport({width: 1200, height: 800});
  await page.setRequestInterception(true);
  const outside = new Set();
  page.on('request', (r) => {
    if (/^(file|data|about):/.test(r.url())) r.continue();
    else {
      outside.add(r.url());
      r.abort();
    }
  });
  const errors = [];
  let rendered = 0, images = 0, links = 0, linksOk = 0, opened = 0, openedOk = 0;
  for (const [pdf, address] of Object.entries(pages)) {
    const file = path.join(dir, pdf.replace(/\.pdf$/, '') + '.html');
    if (!fs.existsSync(file)) {
      errors.push(`${pdf}: no ${path.basename(file)}`);
      continue;
    }
    await page.goto(pathToFileURL(file).href, {waitUntil: 'load', timeout: 20000});
    await settle(page);
    const r = await page.evaluate(() => ({
      h1: (document.querySelector('article h1') || {}).innerText,
      crashed: document.body.innerText.includes('This page crashed'),
      hash: location.hash,
      imgs: [...document.querySelectorAll('article img')].map((i) => i.complete && i.naturalWidth > 0),
    }));
    if (!r.h1 || r.crashed || r.hash !== '#/' + address) {
      errors.push(`${pdf}: did not render (${JSON.stringify(r)})`);
      continue;
    }
    rendered++;
    images += r.imgs.length;
    if (r.imgs.includes(false)) errors.push(`${pdf}: ${r.imgs.filter((x) => !x).length} images did not load`);
    const toc = await page.$$('.table-of-contents a');
    if (toc.length > 1) {
      // a link to a section, from the page's table of contents
      const link = toc[Math.min(toc.length - 1, 3)];
      const id = decodeURIComponent((await link.evaluate((a) => a.getAttribute('href'))).split('#').pop());
      await page.evaluate(() => window.scrollTo(0, 0));
      await link.click();
      await pause(800);
      links++;
      if (scrolledTo(await page.evaluate(sectionPlace, id))) linksOk++;
      else errors.push(`${pdf}: the link to section ${id} did not scroll to it`);
      // the same page opened at that section
      await page.goto(pathToFileURL(path.join(dir, 'index.html')).href + '#/' + address + '#' + id, {waitUntil: 'load'});
      await page.reload({waitUntil: 'load'});
      await settle(page);
      await pause(800);
      opened++;
      if (scrolledTo(await page.evaluate(sectionPlace, id))) openedOk++;
      else errors.push(`${pdf}: opened at section ${id}, not scrolled to it`);
    }
  }
  await browser.close();
  const n = Object.keys(pages).length;
  console.log(
    `${n} TIPS, ${rendered} rendered, ${images} images, section links ${linksOk}/${links},` +
      ` opened at a section ${openedOk}/${opened}, requests outside: ${outside.size}`,
  );
  for (const e of errors.slice(0, 30)) console.log('  ' + e);
  for (const u of [...outside].slice(0, 10)) console.log('  outside: ' + u);
  process.exit(errors.length || outside.size ? 1 : 0);
})();
