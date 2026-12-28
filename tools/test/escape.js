// Run and jump at random from everywhere. Nobody should get off the map, inside a wall, or onto a roof.
allOpen();
let seed = 5; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647;
const seen = { minX: 1e9, maxX: -1e9, minY: 1e9, maxY: -1e9, highest: 0, stepsInsideSomething: 0, steps: 0 }, blocked = [];
const from = [...D.jumps.map(j => [j[1], j[2]]), ...D.spawns.filter(s => !s.path).map(s => [s.x, s.y]), [-600, 220], [-1120, 60], [-640, -1056], [-500, 1056], [-500, 1568], [2100, 1408]];
for (const [x, y] of from) {
  const z = floorUnder(x, y, 60);
  if (inTheWay(x, y, z) >= 0) { blocked.push([x, y]); continue; }
  for (let n = 0; n < 5; n++) {
    put(x, y, z); p.yaw = rnd() * 6.28; keys.clear(); keys.add('KeyW'); keys.add('ShiftLeft');
    for (let i = 0; i < 900; i++) {
      if (i % 45 === 0) p.yaw += (rnd() - .5) * 2.6;
      if (rnd() < .07) keys.add('Space'); else keys.delete('Space');
      step(1 / 60); seen.steps++;
      seen.minX = Math.min(seen.minX, p.x); seen.maxX = Math.max(seen.maxX, p.x); seen.minY = Math.min(seen.minY, p.y); seen.maxY = Math.max(seen.maxY, p.y); seen.highest = Math.max(seen.highest, p.z);
      if (inTheWay(p.x, p.y, p.z + .02) >= 0) seen.stepsInsideSomething++;
    }
  }
}
for (const k of ['minX', 'maxX', 'minY', 'maxY', 'highest']) seen[k] = Math.round(seen[k]);
const [x0, y0, w, h] = D.size;
if (seen.minX < x0 || seen.maxX > x0 + w || seen.minY < y0 || seen.maxY > y0 + h) seen.problem = 'FAIL: someone got off the map';
if (seen.highest > 150) seen.problem = 'FAIL: someone got onto a roof';
if (seen.stepsInsideSomething) seen.problem = 'FAIL: someone ended up inside something';
if (blocked.length) seen.problem = `FAIL: something is on top of ${JSON.stringify(blocked)}`;
return seen;
