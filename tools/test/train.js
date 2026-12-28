// A bot runs each loop in KEYS for 90 seconds with 24 zombies after it, down the middle of the path, sprinting whenever they
// get close. It never steers round anyone, so expect hits: on the first version of the park it took 57 in the last 55 seconds
// round Ricky's car, 40 round Julian's lot and 0 to 32 elsewhere, and that map was easy to train on.
allOpen();
const out = {};
let seed = 77; Math.random = () => (seed = seed * 16807 % 2147483647) / 2147483647;
for (const r of ROUTES.filter(r => r.closed && KEYS.includes(r.key))) {
  zombies.length = 0; loose = true; looseFor = safeFor = bestSafe = 0; nextSpawn = 0.3; nextPath = 0; hitWait = 0; hurt = 0;
  const path = middle(r.points);
  put(...path[0], floorUnder(...path[0], 60)); keys.clear(); keys.add('KeyW');
  let at = 1, hits = 0, late = 0, laps = 0, was = 0, stuck = 0; const line = [];
  for (let t = 0; t < 90; t += 1 / 40) {
    const [x, y] = path[at % path.length];
    if (Math.hypot(x - p.x, y - p.y) < 30) { at++; if (at % path.length === 1) laps++; }
    p.yaw = Math.atan2(y - p.y, x - p.x);
    let near = 1e9; for (const z of zombies) if (z.z > -5) near = Math.min(near, Math.hypot(z.x - p.x, z.y - p.y));
    if (near < 420 || t < 12) keys.add('ShiftLeft'); else if (near > 520) keys.delete('ShiftLeft');
    const ox = p.x, oy = p.y; step(1 / 40); if (Math.hypot(p.x - ox, p.y - oy) < 1) stuck += 1 / 40;
    moveZombies(1 / 40);
    if (hurt === 1 && was < 1) { hits++; if (t > 35) late++; }
    was = hurt;
    if (t > 60) line.push(zombies.filter(z => (z.x - p.x) * Math.cos(p.yaw) + (z.y - p.y) * Math.sin(p.yaw) < 60 && Math.hypot(z.x - p.x, z.y - p.y) < 1000).length / Math.max(1, zombies.length));
  }
  keys.clear();
  out[`${r.key} ${r.name}`] = `${Math.round(line.reduce((a, b) => a + b, 0) / line.length * 100)}% of ${zombies.length} in line, hits ${hits}, after the first 35 s ${late}, laps ${laps}${stuck > 3 ? `, STUCK for ${stuck.toFixed(0)} s` : ''}`;
}
return out;
