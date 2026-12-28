// Helpers for the tests. Everything else comes from the built 3D page.
const allOpen = () => { D.doors.forEach(d => opened.add(d.n)); setSolids(); mapPaths(); };
const allShut = () => { opened.clear(); setSolids(); mapPaths(); };
const put = (x, y, z = 0) => { Object.assign(p, { x, y, z, vx: 0, vy: 0, vz: 0, yaw: 0, pitch: 0, grounded: true, eye: z + 60 }); };
const ROUTES = D.routes.map(([key, name, closed, points]) => ({ key, name, closed, points }));

// Sprint from point to point. Gives the time taken, or says where it got stuck.
function go(points, timeout = 14) {
  put(...points[0]);
  keys.clear(); keys.add('KeyW'); keys.add('ShiftLeft');
  let total = 0;
  for (const [x, y] of points) {
    let t = 0;
    while (Math.hypot(x - p.x, y - p.y) > 22) {
      p.yaw = Math.atan2(y - p.y, x - p.x); step(1 / 90); t += 1 / 90;
      if (t > timeout) { keys.clear(); return `STUCK at ${Math.round(p.x)}, ${Math.round(p.y)}, ${Math.round(p.z)} heading for ${x}, ${y}`; }
    }
    total += t;
  }
  keys.clear();
  return +total.toFixed(1);
}
