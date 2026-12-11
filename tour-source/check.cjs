const fs=require('fs'),vm=require('vm'),assert=require('assert');
const context={window:{}};vm.createContext(context);vm.runInContext(fs.readFileSync('dist/data.js','utf8'),context);
const parks=context.window.PARKS,Trip=require('./dist/routes.js');
assert.equal(parks.length,16);assert.equal(new Set(parks.map(p=>p.code)).size,16);
for(const p of parks){assert(fs.existsSync('dist/'+p.image));assert(p.hours&&p.fee&&p.transit&&p.sights.length&&p.days);}
const chosen=codes=>parks.filter(p=>codes.includes(p.code));
assert.equal(Trip.estimate(chosen(['zion','brca'])).min,2);
assert.equal(Trip.estimate(chosen(['zion','brca','monument','antelope','horseshoe','grca'])).min,3);
assert.equal(Trip.estimate(parks).min,28);
assert.equal(Trip.sortStops(parks)[0].code,'jotr');assert.equal(Trip.sortStops(parks).at(-1).code,'sedona');
assert(Trip.matches(chosen(['chcu']),true).length===0);
assert(Trip.matches(chosen(['jotr']),true).every(t=>t.kind==='shared'||t.kind==='transit'));
assert(!Trip.TOURS.find(t=>t.id==='grand12').covers.includes('chcu'));
let ordered=Trip.sortStops(parks);for(let i=1;i<ordered.length;i++){let l=Trip.legFor(ordered[i-1],ordered[i]);assert(l.title&&l.text&&l.url);}
console.log('PASS: 16 parks, assets, all route legs, 2/3/28-day estimates and tour filtering.');
