// Every route can be run, every trailer can be walked through, and every door blocks the way until it is opened.
const out = {};
allOpen();
for (const r of ROUTES) out[`${r.key} ${r.name}`] = go(r.closed ? [...r.points, r.points[0]] : r.points);
out["Julian's, in by the deck and out by the addition"] = go([[-700, 32], [-896, 32], [-896, 180], [-896, 220], [-600, 222], [-400, 226], [-640, 222], [-960, 224], [-1080, 224], [-1120, 120], [-1110, 32], [-1000, 32], [-896, 20], [-896, -220]]);
out['through the salon'] = go([[-384, 1300], [-384, 1100], [-500, 1080], [-644, 1056], [-800, 1070], [-896, 1090], [-896, 1300]]);
out['through the office'] = go([[-640, 1330], [-640, 1500], [-700, 1560], [-820, 1568], [-896, 1610], [-896, 1800]]);
out['into the still'] = go([[900, -2464], [1100, -2464], [1240, -2380]]);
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
