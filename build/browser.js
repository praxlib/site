// Drive the catalogue site in a real browser at phone size.
//   node browser.js open <page>            e.g. open home | open m-sum-product
// Run `npm install` and `npx playwright install chromium` in this folder first.
//   node browser.js search "<words>"       types the words into the search box on the start page and submits
// Prints what a visitor would see as text, then every link on the page, and saves a picture of the page.
const path = require('path');
const fs = require('fs');
const { chromium } = require('playwright');
// the built page: out/index.html, or the file named in PRAXLIB_PAGE
const SITE = require('url').pathToFileURL(path.resolve(process.env.PRAXLIB_PAGE || path.join(__dirname, '../out/index.html'))).href;
const FONT = path.resolve(__dirname, 'node_modules/@fontsource/atkinson-hyperlegible-next/files');
const SHOTS = path.resolve(__dirname, '../out/shots');

(async () => {
  const [cmd, arg] = process.argv.slice(2);
  if (!cmd || !arg) { console.log('usage: node browser.js open <page> | search "<words>"'); process.exit(1); }
  fs.mkdirSync(SHOTS, { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 });
  const errors = [];
  page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
  page.on('pageerror', e => errors.push(String(e)));
  // the site's typeface comes from the web; serve the same typeface from disk so the page looks as it will online
  await page.route('**/*', route => {
    const u = route.request().url();
    if (u.startsWith('file:')) return route.continue();
    if (u.includes('fonts.googleapis.com')) {
      const css = [400, 600, 800].map(w => {
        const b = fs.readFileSync(path.join(FONT, `atkinson-hyperlegible-next-latin-${w}-normal.woff2`)).toString('base64');
        return `@font-face{font-family:'Atkinson Hyperlegible Next';font-weight:${w};font-style:normal;src:url(data:font/woff2;base64,${b}) format('woff2')}`;
      }).join('\n');
      return route.fulfill({ contentType: 'text/css', body: css });
    }
    return route.abort();
  });
  let name;
  if (cmd === 'open') {
    name = arg.replace(/^#/, '');
    await page.goto(SITE + '#' + name);
  } else if (cmd === 'search') {
    name = 'search-' + arg.toLowerCase().replace(/[^a-z0-9]+/g, '-').slice(0, 40);
    await page.goto(SITE + '#home');
    await page.fill('#q-home', arg);
    await page.press('#q-home', 'Enter');
  } else { console.log('unknown command'); process.exit(1); }
  await page.waitForTimeout(400);
  await page.evaluate(() => document.fonts.ready);
  const info = await page.evaluate(() => {
    const links = [...document.querySelectorAll('a[href]')].map(a => {
      const href = a.getAttribute('href');
      const label = (a.innerText || a.getAttribute('aria-label') || '').replace(/\s+/g, ' ').trim();
      return (href.startsWith('#') ? 'page ' + href.slice(1) : 'outside site ' + href) + '  <-  ' + label;
    });
    return { title: document.title, address: location.hash, text: document.body.innerText, links: [...new Set(links)], height: document.documentElement.scrollHeight };
  });
  const shot = path.join(SHOTS, name + '.png');
  await page.screenshot({ path: shot, fullPage: true });
  console.log('TITLE: ' + info.title);
  console.log('ADDRESS: ' + info.address + '   (page is ' + info.height + ' px tall on a 390 px wide phone)');
  console.log('PICTURE: ' + shot);
  console.log('\n----- WHAT THE PAGE SAYS -----\n' + info.text);
  console.log('\n----- LINKS YOU COULD TAP -----\n' + info.links.join('\n'));
  if (errors.length) console.log('\n----- PAGE ERRORS -----\n' + errors.join('\n'));
  await browser.close();
  // a page that reports an error has failed
  if (errors.length) process.exit(1);
})().catch(e => { console.error('BROWSER FAILED: ' + e.message); process.exit(1); });
