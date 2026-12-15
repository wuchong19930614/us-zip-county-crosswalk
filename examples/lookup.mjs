import { existsSync, readFileSync } from 'node:fs';

const zcta = process.argv[2];
if (process.argv.length !== 3 || !/^[0-9]{5}$/.test(zcta)) {
  console.error('Usage: node examples/lookup.mjs 01011');
  process.exit(1);
}
const file = new URL('../zip/' + zcta.slice(0, 3) + '.json', import.meta.url);
const rows = existsSync(file) && JSON.parse(readFileSync(file, 'utf8'))[zcta];
if (!rows) {
  console.error('No Census ZCTA found for ' + zcta);
  process.exit(1);
}
for (const { geoid, name, stateAbbr, share } of rows) {
  console.log(geoid + '  ' + name + ', ' + stateAbbr + '  ' + (share * 100).toFixed(1) + '%');
}
