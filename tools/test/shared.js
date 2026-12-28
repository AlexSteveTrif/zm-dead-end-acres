// Helpers for the tests. The walking and zombie code comes from tools/walk.html, and the map from tools/test/park.py.
// The page only knew floors as high as a deck. The raised trailer at the Dump stands higher, so work the floors out again.
mapPaths = () => {
  for (let j = 0; j < NY; j++) for (let i = 0; i < NX; i++) {
    const x = X0 + (i + 0.5) * CELL, y = Y0 + (j + 0.5) * CELL, tops = [0];
    each(x, y, 0.5, s => { if (s[5] <= 120) tops.push(s[5]); });
    floors[j * NX + i] = tops.sort((a, b) => b - a).find(t => inTheWay(x, y, t + STEP_UP + 0.5, TALL - STEP_UP - 1, 14) < 0) ?? -1;
  }
};
const allOpen = () => { D.doors.forEach(d => opened.add(d.n)); setSolids(); mapPaths(); for (const j of D.indoors) j[3] = floorUnder(j[1], j[2], j[3] + 4); };  // the rink's ice is a little higher than its floor
const allShut = () => { opened.clear(); setSolids(); mapPaths(); };
const put = (x, y, z = 0) => { Object.assign(p, { x, y, z, vx: 0, vy: 0, vz: 0, yaw: 0, pitch: 0, grounded: true, eye: z + 60 }); };
const ROUTES = D.routes.map(([key, name, closed, points, z]) => ({ key, name, closed, points, z }));

// The line a player runs round a loop: the same way round, but down the middle of every path instead of along the wall.
function middle(points) {
  const n = NX * NY, clear = new Int16Array(n).fill(-1), list = [], cost = new Int32Array(n), from = new Int32Array(n);
  for (let a = 0; a < n; a++) if (floors[a] < 0) { clear[a] = 0; list.push(a); }
  for (let a = NX; a < n - NX; a++) if (clear[a] < 0 && AROUND.some(m => !canGo(a, a + m[0]))) { clear[a] = 1; list.push(a); }
  for (let k = 0; k < list.length; k++) for (const m of AROUND) { const b = list[k] + m[0]; if (b >= 0 && b < n && clear[b] < 0) { clear[b] = clear[list[k]] + 1; list.push(b); } }
  const spots = points.map(([x, y]) => {                                       // each corner moves to the roomiest square nearby
    const start = cellAt(x, y), seen = new Map([[start, 0]]), todo = [start]; let best = start;
    for (let k = 0; k < todo.length; k++) { const a = todo[k]; if (Math.min(6, clear[a]) > Math.min(6, clear[best])) best = a; if (seen.get(a) < 5) for (const m of AROUND) if (!seen.has(a + m[0]) && canTurn(a, m)) { seen.set(a + m[0], seen.get(a) + 1); todo.push(a + m[0]); } }
    return best;
  });
  const line = [];
  spots.forEach((start, k) => {                                                // then the way to the next one, where every step near a wall costs more
    const end = spots[(k + 1) % spots.length], ring = Array.from({ length: 128 }, () => []); cost.fill(-1); cost[start] = 0; ring[0].push(start);
    for (let d = 0, empty = 0; empty < 128 && cost[end] !== d; d++) {
      const now = ring[d % 128]; ring[d % 128] = []; empty = now.length ? 0 : empty + 1;
      for (const a of now) if (cost[a] === d) for (const m of AROUND) { const b = a + m[0], c = d + m[3] * (1 + Math.round(16 / Math.max(1, clear[b]) ** 2) / 4 | 0) + 1; if (canTurn(a, m) && (cost[b] < 0 || c < cost[b])) { cost[b] = c; from[b] = a; ring[c % 128].push(b); } }
    }
    const leg = []; for (let a = end; a !== start && leg.length < 999; a = from[a]) leg.unshift(a);
    line.push(...leg.filter((_, i) => i % 3 === 2 || i === leg.length - 1));
  });
  return line.map(a => [X0 + (a % NX + 0.5) * CELL, Y0 + (Math.floor(a / NX) + 0.5) * CELL]);
}

// The way from one spot to another, found the way zombies find it.
function way(from, to) {
  put(...to); measure();
  const points = []; let a = cellAt(from[0], from[1]);
  for (let n = 0; n < 2000 && dist[a] > 0; n++) { a = downhill(a); points.push([X0 + (a % NX + 0.5) * CELL, Y0 + (Math.floor(a / NX) + 0.5) * CELL]); }
  return dist[a] === 0 ? points : [];
}

// Sprint from point to point. Gives the time taken, or says where it got stuck.
function go(points, timeout = 14, z = 0) {
  put(...points[0], z);
  keys.clear(); keys.add('KeyW'); keys.add('ShiftLeft');
  let total = 0;
  for (const [x, y] of points) {
    let t = 0;
    while (Math.hypot(x - p.x, y - p.y) > 8) {
      p.yaw = Math.atan2(y - p.y, x - p.x); step(1 / 90); t += 1 / 90;
      if (t > timeout) { keys.clear(); return `STUCK at ${Math.round(p.x)}, ${Math.round(p.y)}, ${Math.round(p.z)} heading for ${x}, ${y}`; }
    }
    total += t;
  }
  keys.clear();
  return +total.toFixed(1);
}
