// survey stills at arbitrary song times (show main, full look): node eng_survey.mjs <outdir> <t,t,..> [from] [to] [mblur]
import { openEngine } from './eng_page.mjs'; import fs from 'node:fs';
const [out, tl, from = '86.385', to = '123.35', mb = '0'] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
const E = await openEngine({ from: +from, to: +to, mblur: +mb });
for (const t of tl.split(',').map(Number)) {
  await E.page.evaluate((tt) => window.ENGINE.render(tt), t);
  const png = await E.page.evaluate(() => window.ENGINE.capture()); fs.writeFileSync(`${out}/t${t.toFixed(3)}.png`, Buffer.from(png, 'base64'));
  console.log('t', t);
}
await E.close();
