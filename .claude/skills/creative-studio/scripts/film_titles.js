// Hebrew titles as transparent 1080x1920 PNGs.  node film_titles.js OUTDIR FONTDIR(@fontsource/heebo/files)
const { chromium } = require('playwright'), fs = require('fs');
const [out, fonts] = process.argv.slice(2);
const steps = [['קופסאות', 'קודם כל גדלים'], ['צורות', 'כנף, גלגלים, דיפיוזר'], ['חומרים', 'צבע, קרבון וגומי'], ['אספלט', 'מרקם אמיתי במקום אפור'],
  ['עולם', 'יער, גדר ושלטים'], ['אור', 'דמדומים וזרקורים'], ['גשם', 'הכביש הופך למראה'], ['צילום', 'ערפל, זוהר ותנועת מצלמה']];
const face = ['hebrew', 'latin'].flatMap(s => [500, 900].map(w => `@font-face{font-family:H;font-weight:${w};src:url(data:font/woff2;base64,${
  fs.readFileSync(`${fonts}/heebo-${s}-${w}-normal.woff2`).toString('base64')});unicode-range:${s === 'hebrew' ? 'U+0590-05FF,U+20AA' : 'U+0000-00FF,U+2190-21FF'}}`)).join('');
const css = `${face}*{box-sizing:border-box}body{margin:0;width:1080px;height:1920px;font-family:H;color:#fff;direction:rtl;position:relative}
.top{position:absolute;top:210px;right:72px;left:72px}.bar{display:flex;gap:10px;margin-bottom:34px}.bar i{flex:1;height:9px;border-radius:9px;background:#ffffff55}.bar i.on{background:#ff6a13}
.row{display:flex;align-items:center;gap:26px}.n{font-weight:900;font-size:150px;line-height:1;text-shadow:0 6px 30px #0009}.t{font-weight:900;font-size:92px;line-height:1.1;background:#ff6a13;color:#0b0d12;padding:2px 30px 8px;border-radius:14px}
.s{font-weight:500;font-size:46px;margin-top:20px;text-shadow:0 3px 18px #000c}.tag{position:absolute;top:140px;right:72px;font-weight:500;font-size:34px;direction:ltr;text-shadow:0 2px 12px #000c}
.half{position:absolute;top:330px;font-weight:900;font-size:120px;text-shadow:0 8px 40px #000b}.q{font-weight:900;font-size:82px;line-height:1.15;text-shadow:0 6px 30px #000c}
.list{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-top:40px}.list span{background:#0b0d12cc;border-radius:12px;padding:12px 24px;font-weight:500;font-size:44px}.list b{color:#ff6a13;margin-left:14px}`;
const tag = '<div class="tag">Claude + Blender</div>';
const pages = { hook: `${tag}<div class="half" style="right:90px">מזה</div><div class="half" style="left:90px">לזה</div>`,
  end: `${tag}<div class="top"><div class="q">איזה שלב<br>שינה הכי הרבה?</div><div class="list">${steps.map((s, i) => `<span><b>${i + 1}</b>${s[0]}</span>`).join('')}</div></div>` };
steps.forEach((s, i) => { pages['step' + (i + 1)] = `${tag}<div class="top"><div class="bar">${steps.map((_, k) => `<i class="${k <= i ? 'on' : ''}"></i>`).join('')}</div><div class="row"><div class="n">${i + 1}</div><div class="t">${s[0]}</div></div><div class="s">${s[1]}</div></div>`; });
(async () => {
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  for (const [n, h] of Object.entries(pages)) {
    await p.setContent(`<style>${css}</style>${h}`); await p.evaluate(() => document.fonts.ready);
    await p.screenshot({ path: `${out}/${n}.png`, omitBackground: true });
  }
  await b.close();
})();
