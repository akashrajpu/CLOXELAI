// Renders razor-sharp transparent RGBA PNG overlays (badge, title card & Hindi/English subtitles).
// Usage: node render_overlays.mjs --title "..." --sub "..." --badge "पूरी कहानी" --title-shot 1 --aspect 16:9 --theme horror
import puppeteer from 'puppeteer-core';
import fs from 'fs';

const args = process.argv.slice(2);
const getArg = (name, defVal) => {
  const idx = args.indexOf(name);
  return idx >= 0 && idx + 1 < args.length ? args[idx + 1] : defVal;
};

const TITLE = getArg('--title', '');
const SUBTITLE = getArg('--sub', '');
const BADGE = getArg('--badge', 'पूरी कहानी');
const TITLE_SHOT = +getArg('--title-shot', '1');
const ASPECT = getArg('--aspect', '16:9');
const THEME = getArg('--theme', 'horror');

const W = ASPECT === '9:16' ? 1080 : 1280;
const H = ASPECT === '9:16' ? 1920 : 720;

const CFG = JSON.parse(fs.readFileSync('zack.json', 'utf8'));
const TIMELINE = JSON.parse(fs.readFileSync('voice/story_timeline.json', 'utf8'));
fs.mkdirSync('out/ov', {recursive: true});

const b = await puppeteer.launch({
  executablePath: process.env.CHROME || CFG.chrome,
  headless: true,
  args: ['--no-sandbox', '--disable-setuid-sandbox', '--disable-dev-shm-usage', '--disable-gpu-watchdog'],
});
const p = await b.newPage();
await p.setViewport({width: W, height: H, deviceScaleFactor: 1});

const badgeBg = THEME === 'horror'
  ? 'linear-gradient(135deg, #b80f0a, #7d0604)'
  : 'linear-gradient(135deg, #1d4ed8, #0f172a)';
const titleGlow = THEME === 'horror' ? 'rgba(200, 35, 10, 0.9)' : 'rgba(56, 189, 248, 0.85)';
const capBottom = ASPECT === '9:16' ? '140px' : '40px';
const capSize = ASPECT === '9:16' ? '44px' : '36px';
const titleSize = ASPECT === '9:16' ? '76px' : '72px';

const CSS = `
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body { width: ${W}px; height: ${H}px; background: transparent; overflow: hidden; font-family: 'Kohinoor Devanagari', 'Devanagari Sangam MN', 'Noto Sans Devanagari', 'Lohit Devanagari', -apple-system, sans-serif; }
  .badge {
    position: absolute; top: 28px; left: 32px;
    background: ${badgeBg};
    color: #fff5e6; font-weight: 700; font-size: 24px;
    padding: 8px 20px; border-radius: 6px;
    border: 1.5px solid rgba(255, 210, 120, 0.7);
    box-shadow: 0 4px 18px rgba(0, 0, 0, 0.75);
  }
  .title-card {
    position: absolute; top: 17%; left: 50%; transform: translateX(-50%);
    width: 90%; text-align: center;
  }
  .title-main {
    font-size: ${titleSize}; font-weight: 800; color: #f6cf78;
    text-shadow: 0 0 28px ${titleGlow}, 0 4px 0 #1a0604, -3px -3px 0 #000, 3px -3px 0 #000, -3px 3px 0 #000, 3px 3px 0 #000;
  }
  .title-sub {
    margin-top: 8px; font-size: 24px; font-weight: 600; color: #ffe8d6;
    text-shadow: 0 2px 10px rgba(0,0,0,0.95), -2px -2px 0 #000, 2px 2px 0 #000;
    letter-spacing: 2px;
  }
  .cap {
    position: absolute; bottom: ${capBottom}; left: 50%; transform: translateX(-50%);
    width: 88%; text-align: center;
    font-size: ${capSize}; font-weight: 700; line-height: 1.32; color: #ffffff;
    text-shadow:
      -2.5px -2.5px 0 #000, 2.5px -2.5px 0 #000,
      -2.5px 2.5px 0 #000, 2.5px 2.5px 0 #000,
      0 -3px 0 #000, 0 3px 0 #000, -3px 0 0 #000, 3px 0 0 #000,
      0 6px 18px rgba(0,0,0,0.95);
  }
`;

for (let idx = 0; idx < TIMELINE.length; idx++) {
  const sc = TIMELINE[idx];
  const showTitle = TITLE && idx === TITLE_SHOT;
  const html = `<!doctype html><html><head><meta charset="utf-8"><style>${CSS}</style></head><body>
    ${BADGE ? `<div class="badge">${BADGE}</div>` : ''}
    ${showTitle ? `<div class="title-card"><div class="title-main">${TITLE}</div>${SUBTITLE ? `<div class="title-sub">${SUBTITLE}</div>` : ''}</div>` : ''}
    <div class="cap">${sc.caption}</div>
  </body></html>`;
  await p.setContent(html);
  await p.screenshot({path: `out/ov/ov_${sc.id}.png`, omitBackground: true});
}

await p.setContent(`<!doctype html><html><head><meta charset="utf-8"><style>${CSS}</style></head><body>${BADGE ? `<div class="badge">${BADGE}</div>` : ''}</body></html>`);
await p.screenshot({path: `out/ov/badge.png`, omitBackground: true});

await b.close();
console.log('OVERLAYS READY:', TIMELINE.length + 1);
