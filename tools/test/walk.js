// Every route can be run, every trailer, room and doorway can be walked through, and every door blocks the way until it is opened.
const out = {};
allOpen();
for (const r of ROUTES) out[`${r.key} ${r.name}`] = go(r.closed ? [...r.points, r.points[0]] : r.points, 14, r.z);
for (const [name, x, y, z] of D.indoors) {                              // from the start into every trailer, and back out
  const inn = way(D.start, [x, y, z]), back = way([x, y], [...D.start, 0]);
  out[`into ${name} and back`] = inn.length && back.length ? [go([D.start, ...inn]), go([[x, y], ...back], 14, z)] : 'FAIL: no way in';
}
for (const [name, a, b] of D.gaps) {                                    // through every doorway, both ways
  const there = go([a, b], 3), back = go([b, a], 3);
  if (typeof there !== 'number' || typeof back !== 'number') out[`FAIL at ${name}`] = { there, back };
}
out['doorways walked through, both ways'] = D.gaps.length;
for (const [name, a, b] of D.lengths) {                                 // from one end of every room to the other, without going round through somewhere else
  const line = way(a, [b[0], b[1], floorUnder(b[0], b[1], b[2] + 4)]), direct = Math.hypot(b[0] - a[0], b[1] - a[1]);
  let long = 0, at = a;
  for (const p of line) { long += Math.hypot(p[0] - at[0], p[1] - at[1]); at = p; }
  if (!line.length || long > direct * 1.35 + 60) out[`FAIL in ${name}`] = line.length ? `${Math.round(long)} units to get ${Math.round(direct)} across the room` : 'no way across the room';
}
out['rooms walked from end to end'] = D.lengths.length;
out['along the dock'] = go([[1300, 1408], [1760, 1408], [2120, 1408]]);
allShut();
for (const d of D.doors) {
  const [a, b, c, e] = d.rect, tall = c - a > e - b, mx = (a + c) / 2, my = (b + e) / 2, way = tall ? [[mx, e + 60], [mx, b - 60]] : [[a - 60, my], [c + 60, my]];
  const shut = go(way, 2); opened.add(d.n); setSolids();
  const open = go(way, 3); opened.delete(d.n); setSolids();
  if (!String(shut).startsWith('STUCK') || typeof open !== 'number') out[`FAIL door ${d.n}`] = { shut, open };
}
out['doors checked'] = D.doors.length;
return out;
