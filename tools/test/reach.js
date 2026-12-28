// One zombie from each spawn has to reach a player standing still in every area.
allOpen();
const out = {};
for (const [name, x, y] of [...D.jumps, ["Julian's kitchen", -330, 200], ["J-Roc's", -640, -1056], ['the salon', -500, 1080], ['the office', -500, 1560]]) {
  put(x, y, floorUnder(x, y, 60)); measure();
  const bad = []; let slow = 0, tried = 0;
  for (const s of D.spawns) {
    if (Math.hypot(s.x - x, s.y - y) > 2400 || (!s.path && dist[cellAt(s.x, s.y)] > 2200)) continue;      // too far: the page moves these closer
    tried++; zombies.length = 0; loose = true; looseFor = 60; nextSpawn = nextPath = 1e9;
    zombies.push({ x: s.x, y: s.y, z: -76, yaw: 0, path: s.path || null, age: 0, pace: 1, look: 0, swing: 0 });
    let t = 0, got = false;
    while (t < 45 && zombies.length) { moveZombies(1 / 40); t += 1 / 40; if (zombies[0] && Math.hypot(x - zombies[0].x, y - zombies[0].y) < 40) { got = true; break; } }
    if (got) slow = Math.max(slow, t); else bad.push(s.n + (zombies[0] ? ` stopped at ${Math.round(zombies[0].x)}, ${Math.round(zombies[0].y)}` : ' lost its way'));
  }
  out[name] = bad.length ? { tried, bad } : `all ${tried} arrive, slowest ${slow.toFixed(0)} s`;
}
return out;
