/* il-nd.js: the workshop room in 3D (Components/Room). Five people around a table and the wall behind them, drawn from
   the simulator's own state; the same facts stand in words beside it.
   var room = ILND.room(el, state, onPick);  room.update(state);  room.dispose();
   state = { people: [{ id, name, mood: closed|quiet|neutral|lean }], wall: ["note", ...], left, minutes, speaker }
   Poses: closed = leaning back, arms folded, looking away. quiet = upright, eyes down, hands in the lap.
   neutral = forearms on the table. lean = forward, hands out. */
(function () {
  'use strict';
  var SEATS = [[-1.82, 0.16, 1.22], [-1.04, -1.0, 0.5], [0, -1.26, 0], [1.04, -1.0, -0.5], [1.82, 0.16, -1.22]];   // x, z, turn
  var LOOK = [ // skin, hair, top, hair style
    ['#c98e6b', '#3a2a22', '#5d7f78', 'bob'], ['#8a5a3c', '#1d1815', '#3f5f86', 'short'], ['#e2b595', '#a9a29a', '#8b5e4a', 'bun'],
    ['#b97a56', '#241c18', '#6f6a93', 'short'], ['#efc7a9', '#8a4b2a', '#7d8a4e', 'long']];
  var POSE = { // lean (rad, + = towards the table), head pitch, head yaw, body turn, then the hands in the body's own space (x mirrored for the left)
    closed: { lean: -0.26, pitch: -0.05, yaw: 0.62, twist: 0.42, fold: 1, hx: -0.13, hy: 0.98, hz: 0.25 },
    quiet: { lean: 0.02, pitch: 0.5, yaw: 0, twist: 0, fold: 0, hx: 0.07, hy: 0.68, hz: 0.32 },
    neutral: { lean: 0.06, pitch: 0.04, yaw: 0, twist: 0, fold: 0, hx: 0.17, hy: 0.88, hz: 0.5 },
    lean: { lean: 0.42, pitch: -0.12, yaw: 0, twist: 0, fold: 0, hx: 0.21, hy: 0.9, hz: 0.76 } };
  var KEYS = ['lean', 'pitch', 'yaw', 'twist', 'fold', 'hx', 'hy', 'hz'];

  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function first(p) { return String(p.name).split(' ')[0]; }

  /* the flat version: the same room as a line drawing, shown without WebGL and in print */
  function still(state) {
    var notes = state.wall.map(function (_n, i) { return '<rect x="' + (112 + i * 54) + '" y="' + (34 + (i % 2) * 8) + '" width="42" height="42" rx="2" fill="var(--sticky)"/>'; }).join('');
    var people = state.people.map(function (p, i) {
      var x = 84 + i * 118, y = p.mood === 'lean' ? 178 : p.mood === 'closed' ? 150 : 162, arms;
      if (p.mood === 'closed') arms = '<path d="M' + (x - 20) + ' ' + (y + 40) + 'h40M' + (x - 18) + ' ' + (y + 48) + 'h36"/>';
      else if (p.mood === 'quiet') arms = '<path d="M' + (x - 24) + ' ' + (y + 34) + 'l10 34M' + (x + 24) + ' ' + (y + 34) + 'l-10 34"/>';
      else arms = '<path d="M' + (x - 24) + ' ' + (y + 34) + 'l-8 30h22M' + (x + 24) + ' ' + (y + 34) + 'l8 30h-22"/>';
      return '<g fill="none" stroke="var(--c-ink)" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><circle cx="' + x + '" cy="' + y + '" r="15" fill="var(--c-surface)"/>' +
        '<path d="M' + (x - 25) + ' 246v-' + (246 - y - 34) + 'q0-14 14-14h22q14 0 14 14v' + (246 - y - 34) + '" fill="var(--c-surface)"/>' + arms + '</g>' +
        '<text x="' + x + '" y="276" text-anchor="middle" font-size="15" font-weight="600" fill="var(--c-ink)">' + esc(first(p)) + '</text>';
    }).join('');
    return '<svg viewBox="0 0 640 290" preserveAspectRatio="xMidYMid meet" aria-hidden="true"><rect x="92" y="16" width="456" height="82" rx="4" fill="var(--c-surface)" stroke="var(--c-line)" stroke-width="2"/>' +
      notes + people + '<path d="M20 248h600" stroke="var(--c-ink)" stroke-width="4" stroke-linecap="round"/></svg>';
  }

  function noteTexture(T, text) {
    var c = document.createElement('canvas'), g = c.getContext('2d'); c.width = c.height = 256;
    g.fillStyle = '#f7d046'; g.fillRect(0, 0, 256, 256);
    g.fillStyle = 'rgba(29,28,26,.08)'; g.fillRect(0, 0, 256, 26);
    g.fillStyle = '#1d1c1a'; g.font = '600 27px "Instrument Sans", system-ui, sans-serif';
    var line = '', y = 64, words = String(text).split(/\s+/);
    for (var i = 0; i < words.length; i++) {
      var next = line ? line + ' ' + words[i] : words[i];
      if (g.measureText(next).width > 222 && line) { g.fillText(line, 17, y); y += 33; line = words[i]; if (y > 235) { line = ''; break; } } else line = next;
    }
    if (line) g.fillText(line, 17, y);
    var t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; return t;
  }

  function room(el, state, onPick) {
    var api = null, box = el.querySelector('.nd-still');
    if (!box) { box = document.createElement('div'); box.className = 'nd-still'; el.appendChild(box); }
    box.innerHTML = still(state);
    if (!window.ND) return { update: function (s) { box.innerHTML = still(s); }, dispose: function () {} };
    var stage = ND.stage(el, {
      fov: 30, camera: [0, 2.7, 6], look: [0, 1.26, -0.5],
      build: function (ctx) {
        var T = ctx.THREE, S = ctx.scene, mats = {}, sphere = new T.SphereGeometry(1, 20, 14), tube = new T.CylinderGeometry(1, 1, 1, 12), cube = new T.BoxGeometry(1, 1, 1);
        function mat(hex, rough) { var k = hex + rough; return mats[k] || (mats[k] = new T.MeshStandardMaterial({ color: hex, roughness: rough == null ? 0.85 : rough })); }
        function mesh(geo, m, parent, x, y, z, sx, sy, sz) {
          var o = new T.Mesh(geo, m); o.position.set(x || 0, y || 0, z || 0); if (sx) o.scale.set(sx, sy, sz); o.castShadow = o.receiveShadow = !m.isMeshBasicMaterial; (parent || S).add(o); return o;
        }
        /* a box with rounded, bevelled edges: w x h is its outline, d its thickness (along z) */
        function slab(w, h, d, r, bev) {
          var s = new T.Shape(), x = w / 2 - bev, y = h / 2 - bev; r = Math.min(r, x, y);
          s.moveTo(-x + r, -y); s.lineTo(x - r, -y); s.quadraticCurveTo(x, -y, x, -y + r); s.lineTo(x, y - r); s.quadraticCurveTo(x, y, x - r, y);
          s.lineTo(-x + r, y); s.quadraticCurveTo(-x, y, -x, y - r); s.lineTo(-x, -y + r); s.quadraticCurveTo(-x, -y, -x + r, -y);
          var g = new T.ExtrudeGeometry(s, { depth: Math.max(0.001, d - bev * 2), bevelEnabled: true, bevelThickness: bev, bevelSize: bev, bevelSegments: 3, curveSegments: 8 }); g.translate(0, 0, -(d - bev * 2) / 2); return g;
        }
        /* a round spot that fades to nothing: the floor's end and the shade where something touches it */
        function fade(inner) {
          var c = document.createElement('canvas'), g = c.getContext('2d'); c.width = c.height = 256; var q = g.createRadialGradient(128, 128, 0, 128, 128, 128);
          q.addColorStop(0, '#fff'); q.addColorStop(inner, '#fff'); q.addColorStop(inner + (1 - inner) * 0.5, '#5a5a5a'); q.addColorStop(1, '#000'); g.fillStyle = q; g.fillRect(0, 0, 256, 256); return new T.CanvasTexture(c);
        }
        var tint = { board: new T.MeshStandardMaterial({ roughness: 0.7 }), frame: new T.MeshStandardMaterial({ roughness: 0.6 }),
          floor: new T.MeshStandardMaterial({ roughness: 1, transparent: true, depthWrite: false, alphaMap: fade(0.3) }), pane: new T.MeshBasicMaterial({ color: '#fff' }), leaf: new T.MeshStandardMaterial({ color: '#5c7a4a', roughness: 0.8 }), chair: new T.MeshStandardMaterial({ roughness: 0.8 }), shade: new T.MeshBasicMaterial({ color: 0x000000, transparent: true, opacity: 0.2, depthWrite: false, alphaMap: fade(0.15) }) };
        ctx.renderer.shadowMap.enabled = true; ctx.renderer.shadowMap.type = T.PCFSoftShadowMap;
        var sky = new T.HemisphereLight(0xffffff, 0x8d8478, 1.1), sun = new T.DirectionalLight(0xffe7bd, 3), fill = new T.DirectionalLight(0xdfe8ff, 0.7);
        sun.position.set(-4.6, 4.8, 2.6); sun.target.position.set(0, 0.6, -0.5); fill.position.set(4, 3, 4); S.add(sky, sun, sun.target, fill);
        sun.castShadow = true; sun.shadow.mapSize.setScalar(ctx.small ? 1024 : 2048); sun.shadow.bias = -0.0006; sun.shadow.normalBias = 0.02; sun.shadow.radius = 5;
        var sc = sun.shadow.camera; sc.left = sc.bottom = -3.6; sc.right = sc.top = 3.6; sc.near = 1; sc.far = 13;
        function theme() {
          var surface = ctx.color('--c-surface', '#fff'), dark = surface.r + surface.g + surface.b < 1;
          tint.board.color.set(dark ? '#e6e1d6' : '#ffffff'); tint.frame.color.set(dark ? '#6b6357' : '#4a443b'); tint.pane.color.set(dark ? '#f3d9a4' : '#fff4d6');
          tint.floor.color.set(dark ? '#544c40' : '#d9d0bd'); tint.chair.color.set(dark ? '#4d6a78' : '#4f6b78');
          sky.intensity = dark ? 0.9 : 1.35; sun.intensity = dark ? 2.9 : 2.6; tint.shade.opacity = dark ? 0.5 : 0.3;
        }
        theme();
        // the set: a floor that fades out, a whiteboard on a stand, a window that gives the light, a plant
        var ground = mesh(new T.CircleGeometry(1, 64), tint.floor, S, 0, 0, -0.5, 3.0, 2.0, 1); ground.rotation.x = -Math.PI / 2; ground.castShadow = false; ground.renderOrder = -2;
        function contact(x, z, w, d) { var m = mesh(new T.CircleGeometry(1, 32), tint.shade, S, x, 0.006, z, w, d, 1); m.rotation.x = -Math.PI / 2; m.renderOrder = -1; }
        contact(0, -0.05, 1.5, 0.95); contact(-2.35, -1.75, 0.6, 0.3); contact(2.4, -1.6, 0.42, 0.34); contact(0, -2.15, 1.7, 0.32);
        mesh(slab(3.02, 1.34, 0.07, 0.06, 0.02), tint.frame, S, 0, 2.3, -2.16); mesh(slab(2.9, 1.22, 0.04, 0.03, 0.008), tint.board, S, 0, 2.3, -2.12); mesh(slab(1.5, 0.05, 0.12, 0.02, 0.012), tint.frame, S, 0, 1.62, -2.07);
        [-1.3, 1.3].forEach(function (x) { mesh(tube, tint.frame, S, x, 0.85, -2.17, 0.03, 1.66, 0.03); mesh(slab(0.07, 0.6, 0.05, 0.03, 0.015), tint.frame, S, x, 0.03, -2.14).rotation.x = Math.PI / 2; });
        var win = new T.Group(); win.position.set(-2.38, 0, -1.78); win.rotation.y = 0.5; S.add(win);
        [[-0.2, 1], [0.2, 1], [-0.2, 1.72], [0.2, 1.72], [-0.2, 2.44], [0.2, 2.44]].forEach(function (p) { mesh(cube, tint.pane, win, p[0], p[1], 0, 0.36, 0.67, 0.02); });
        [-0.415, 0, 0.415].forEach(function (x) { mesh(cube, tint.frame, win, x, 1.42, 0, x ? 0.06 : 0.035, 2.84, 0.07); }); [0.03, 0.62, 1.36, 2.08, 2.81].forEach(function (y) { mesh(cube, tint.frame, win, 0, y, 0, 0.89, y > 1 && y < 2.5 ? 0.035 : 0.06, 0.07); });
        mesh(cube, tint.frame, win, 0, 0.33, 0, 0.8, 0.55, 0.04);
        mesh(new T.CylinderGeometry(0.2, 0.15, 0.36, 24), mat('#c9764a', 0.8), S, 2.4, 0.18, -1.6);
        for (var lf = 0; lf < 11; lf++) { var ang = lf * 2.4, up1 = 0.35 + (lf % 4) * 0.17, le = mesh(sphere, tint.leaf, S, 2.4 + Math.cos(ang) * 0.17, 0.4 + up1, -1.6 + Math.sin(ang) * 0.17, 0.065, 0.3, 0.018); le.rotation.set(Math.sin(ang) * 0.5, -ang, -Math.cos(ang) * 0.5); }
        // the table: one oval top with a rounded edge on two feet
        var oak = mat('#b98a56', 0.5), oval = new T.Shape(); oval.absellipse(0, 0, 1.5, 0.78, 0, Math.PI * 2);
        var topGeo = new T.ExtrudeGeometry(oval, { depth: 0.03, bevelEnabled: true, bevelThickness: 0.022, bevelSize: 0.03, bevelSegments: 4, curveSegments: 48 }); topGeo.rotateX(-Math.PI / 2);
        mesh(topGeo, oak, S, 0, 0.745, -0.05);
        [-0.75, 0.75].forEach(function (x) { mesh(tube, tint.frame, S, x, 0.38, -0.05, 0.055, 0.72, 0.055); mesh(slab(0.1, 0.8, 0.045, 0.04, 0.015), tint.frame, S, x, 0.03, -0.05).rotation.x = Math.PI / 2; });
        [[-0.62, 0.2, 0.25], [0.78, -0.28, -0.3], [-0.45, -0.42, -0.1]].forEach(function (p) { mesh(cube, mat('#f4f1ea'), S, p[0], 0.801, p[1], 0.22, 0.006, 0.3).rotation.y = p[2]; });
        [[-1.0, 0.24], [0.28, -0.44], [1.12, 0.2]].forEach(function (p) { mesh(tube, mat('#e9e4d8', 0.35), S, p[0], 0.85, p[1], 0.04, 0.1, 0.04); mesh(tube, mat('#3d2a1c', 0.4), S, p[0], 0.898, p[1], 0.034, 0.006, 0.034); });
        // you, at the near end: an open notebook and a pen
        mesh(slab(0.44, 0.28, 0.014, 0.02, 0.004), mat('#26241f'), S, 0.12, 0.806, 0.38).rotation.x = -Math.PI / 2; mesh(cube, mat('#ffffff'), S, 0.12, 0.815, 0.38, 0.4, 0.008, 0.24); mesh(tube, mat('#f2b705', 0.4), S, 0.42, 0.81, 0.36, 0.01, 0.2, 0.01).rotation.set(Math.PI / 2, 0, 0.5);
        // the clock stands on the table: its hand shows the minutes used
        var clock = new T.Group(); clock.position.set(0.66, 0.93, 0.18); clock.rotation.set(-0.2, -0.12, 0); clock.scale.setScalar(0.42); S.add(clock);
        var rim = mesh(tube, tint.frame, clock, 0, 0, 0, 0.36, 0.14, 0.36), face = mesh(tube, tint.board, clock, 0, 0, 0.05, 0.31, 0.06, 0.31); rim.rotation.x = face.rotation.x = Math.PI / 2;
        for (var k = 0; k < 4; k++) { var a = k * Math.PI / 2; mesh(cube, tint.frame, clock, Math.sin(a) * 0.24, Math.cos(a) * 0.24, 0.085, k % 2 ? 0.07 : 0.025, k % 2 ? 0.025 : 0.07, 0.01); }
        var hand = new T.Group(); hand.position.z = 0.095; clock.add(hand); mesh(cube, mat('#b42318', 0.5), hand, 0, 0.1, 0, 0.034, 0.23, 0.01);
        var seatGeo = slab(0.5, 0.48, 0.08, 0.14, 0.03), backGeo = slab(0.48, 0.5, 0.07, 0.16, 0.03);
        var marker = mesh(new T.ConeGeometry(0.075, 0.13, 4), new T.MeshBasicMaterial({ color: '#f2b705' }), S, 0, 1.6, 0); marker.rotation.x = Math.PI; marker.visible = false;   // over whoever spoke last

        var up = new T.Vector3(0, 1, 0), v = new T.Vector3();
        function limb(m, a, b, r) { v.subVectors(b, a); var d = v.length(); m.position.addVectors(a, b).multiplyScalar(0.5); m.scale.set(r, d, r); m.quaternion.setFromUnitVectors(up, v.divideScalar(d || 1)); }
        function person(p, i) {
          var L = LOOK[i % LOOK.length], seat = SEATS[i], g = new T.Group(); g.position.set(seat[0], 0, seat[1]); g.rotation.y = seat[2]; S.add(g);
          var skin = mat(L[0], 0.7), top = mat(L[2]), hair = mat(L[1], 0.9), dark = mat('#38342e');
          contact(seat[0], seat[1], 0.52, 0.52);
          mesh(seatGeo, tint.chair, g, 0, 0.44, 0).rotation.x = -Math.PI / 2; mesh(backGeo, tint.chair, g, 0, 0.86, -0.29).rotation.x = -0.1; mesh(slab(0.07, 0.4, 0.04, 0.02, 0.01), tint.frame, g, 0, 0.58, -0.3);
          mesh(tube, tint.frame, g, 0, 0.23, 0, 0.03, 0.38, 0.03); for (var sp = 0; sp < 5; sp++) { var b5 = sp * 1.2566; limb(mesh(tube, tint.frame, g), new T.Vector3(0, 0.07, 0), new T.Vector3(Math.sin(b5) * 0.27, 0.03, Math.cos(b5) * 0.27), 0.02); }
          [-0.1, 0.1].forEach(function (x) {
            limb(mesh(tube, dark, g), new T.Vector3(x, 0.54, 0), new T.Vector3(x * 1.2, 0.53, 0.42), 0.078); mesh(sphere, dark, g, x * 1.2, 0.53, 0.42, 0.078, 0.078, 0.078);
            limb(mesh(tube, dark, g), new T.Vector3(x * 1.2, 0.53, 0.42), new T.Vector3(x * 1.2, 0.08, 0.36), 0.06); mesh(sphere, mat('#1f1c18', 0.5), g, x * 1.2, 0.05, 0.43, 0.055, 0.045, 0.12); });
          var body = new T.Group(); body.position.set(0, 0.5, -0.03); g.add(body);
          mesh(sphere, top, body, 0, 0.08, 0, 0.19, 0.15, 0.145); mesh(new T.CylinderGeometry(0.2, 0.17, 0.42, 18), top, body, 0, 0.26, 0, 1, 1, 0.68); mesh(sphere, top, body, 0, 0.46, 0, 0.215, 0.085, 0.135);
          mesh(tube, skin, body, 0, 0.56, 0.005, 0.052, 0.12, 0.052);
          var head = new T.Group(); head.position.set(0, 0.715, 0.02); head.scale.setScalar(1.16); body.add(head);
          mesh(sphere, skin, head, 0, 0.02, 0, 0.108, 0.137, 0.118); mesh(sphere, skin, head, 0, 0, 0.115, 0.017, 0.024, 0.022);
          [-0.041, 0.041].forEach(function (x) { mesh(sphere, mat('#1d1815', 0.4), head, x, 0.032, 0.107, 0.0115, 0.0145, 0.008); });
          mesh(new T.SphereGeometry(1, 20, 12, 0, Math.PI * 2, 0, Math.PI * 0.52), hair, head, 0, 0.045, -0.016, 0.121, 0.125, 0.127).rotation.x = -0.3;
          if (L[3] !== 'short') mesh(sphere, hair, head, 0, L[3] === 'long' ? -0.07 : 0, -0.062, 0.12, L[3] === 'long' ? 0.19 : 0.14, 0.082);
          if (L[3] === 'bun') mesh(sphere, hair, head, 0, 0.15, -0.09, 0.055, 0.055, 0.055);
          var arms = [-1, 1].map(function (s) { return { s: s, upper: mesh(tube, top, g), fore: mesh(tube, top, g), elbow: mesh(sphere, top, g, 0, 0, 0, 0.05, 0.05, 0.05), hand: mesh(sphere, skin, g, 0, 0, 0, 0.042, 0.06, 0.03) }; });
          g.traverse(function (o) { if (o.isMesh) o.userData.person = p.id; });
          ctx.pickables.push(g);
          return { id: p.id, g: g, body: body, head: head, arms: arms, now: null, goal: POSE[p.mood] || POSE.neutral, turn: seat[2], away: seat[2] < 0 ? -1 : 1, phase: i * 1.7 };
        }
        var folk = state.people.map(person), sh = new T.Vector3(), hd = new T.Vector3(), el2 = new T.Vector3(), tmp = new T.Vector3(), out = new T.Vector3();
        function pose(f, t) {
          var n = f.now, breath = t == null ? 0 : Math.sin(t * 1.5 + f.phase) * 0.006;
          f.body.rotation.set(n.lean + breath, n.twist * f.away, 0); f.body.updateMatrix();
          f.head.rotation.set(n.pitch - n.lean * 0.6, n.yaw * f.away - f.turn * 0.25 * (1 - Math.min(1, Math.abs(n.yaw) * 2)), 0);
          f.arms.forEach(function (a) {
            sh.set(a.s * 0.205, 0.44, 0).applyMatrix4(f.body.matrix);
            if (n.fold > 0.5) hd.set(-a.s * 0.08, n.hy + a.s * 0.035, n.hz + a.s * 0.02); else hd.set(a.s * n.hx, n.hy, n.hz); if (n.fold > 0.5) hd.applyAxisAngle(up, n.twist * f.away);
            var U = 0.27, F = 0.27; tmp.subVectors(hd, sh); var d = Math.min(tmp.length(), U + F - 0.005); tmp.normalize(); hd.copy(sh).addScaledVector(tmp, d);
            var along = (U * U - F * F + d * d) / (2 * d), h = Math.sqrt(Math.max(0, U * U - along * along));
            out.set(a.s * (n.fold > 0.5 ? 0.55 : 0.5), -1, n.fold > 0.5 ? 0.25 : -0.35); out.addScaledVector(tmp, -out.dot(tmp)).normalize();
            el2.copy(sh).addScaledVector(tmp, along).addScaledVector(out, h);
            limb(a.upper, sh, el2, 0.05); limb(a.fore, el2, hd, 0.04); a.elbow.position.copy(el2);
            a.hand.quaternion.copy(a.fore.quaternion); tmp.subVectors(hd, el2).normalize(); a.hand.position.copy(hd).addScaledVector(tmp, 0.045);   // the hand continues the forearm
          });
        }
        var notes = [], used = 0, usedNow = 0, noteGeo = new T.PlaneGeometry(0.54, 0.54);
        function apply(s, jump) {
          s.people.forEach(function (p, i) { var f = folk[i]; if (!f) return; f.goal = POSE[p.mood] || POSE.neutral; if (jump || !f.now) f.now = Object.assign({}, f.goal); });
          while (notes.length > s.wall.length) { var gone = notes.pop(); S.remove(gone); gone.material.map.dispose(); gone.material.dispose(); }
          for (var i = notes.length; i < s.wall.length; i++) {
            var m = new T.Mesh(noteGeo, new T.MeshStandardMaterial({ map: noteTexture(T, s.wall[i]), roughness: 0.9 }));
            m.userData.home = [-1.1 + (i % 5) * 0.55, (i < 5 ? 2.6 : 2.03) + (i % 2 ? -0.03 : 0.02), -2.085 + i * 0.001]; m.userData.age = jump ? 1 : 0; m.rotation.z = (i % 3 - 1) * 0.045; m.receiveShadow = true; S.add(m); notes.push(m);
          }
          used = (s.minutes - s.left) / s.minutes; if (jump) usedNow = used;
          var who = folk.find(function (f) { return f.id === s.speaker; }); marker.visible = !!who; if (who) marker.position.set(who.g.position.x, 1.68, who.g.position.z);
        }
        function settle(k, t) {
          folk.forEach(function (f) { KEYS.forEach(function (q) { f.now[q] += (f.goal[q] - f.now[q]) * k; }); pose(f, t); });
          notes.forEach(function (m) { m.userData.age = Math.min(1, m.userData.age + k * 0.6); var e = 1 - Math.pow(1 - m.userData.age, 3), h = m.userData.home; m.position.set(h[0] * e, 1.2 + (h[1] - 1.2) * e, 0.4 + (h[2] - 0.4) * e); });
          usedNow += (used - usedNow) * k; hand.rotation.z = -usedNow * Math.PI * 2;
        }
        apply(state, true); settle(1, null);
        api = { apply: apply, theme: theme, snap: function () { settle(1, null); notes.forEach(function (m) { m.userData.age = 1; }); settle(1, null); } };
        return {
          frame: function (t, dt) { if (!ctx.still) settle(1 - Math.exp(-dt * 5), t); },
          resize: function (w, h) { var r = w / h, z = 6.35 * Math.max(1, Math.min(2, 1.42 / r)); ctx.camera.position.set(0, 2.7 + (z - 6) * 0.2, z); ctx.camera.lookAt(0, 1.26, -0.5); },
          pick: function (o) { if (onPick && o.userData.person) onPick(o.userData.person); },
          dispose: function () { api = null; }
        };
      }
    });
    var watch = new MutationObserver(function () { if (api) { api.theme(); stage.redraw(); } });
    watch.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
    return {
      update: function (s) { state = s; box.innerHTML = still(s); if (api) { api.apply(s, false); if (stage.ctx && stage.ctx.still) api.snap(); stage.redraw(); } },
      dispose: function () { watch.disconnect(); stage.dispose(); }
    };
  }
  window.ILND = { room: room };
})();

/* Small browser services for the practice pages, and the pitch recorder.
   ILND.saveText(name, text) · ILND.copy(text) · ILND.voice(cb): the device's French voice name or "" · ILND.say(text)
   ILND.recorder(el, { limit, lang }) -> { limit(seconds), dispose() }: records sound, or sound and picture, on a click;
   the takes stay in this browser (IndexedDB "ilnd-takes", the last three) until the person deletes them. */
(function () {
  'use strict';
  var N = window.ILND;
  N.saveText = function (name, text) {
    var a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([text], { type: 'text/markdown;charset=utf-8' })); a.download = name;
    document.body.appendChild(a); a.click(); a.remove(); setTimeout(function () { URL.revokeObjectURL(a.href); }, 5000);
  };
  N.copy = function (text) {
    function old() { var t = document.createElement('textarea'); t.value = text; t.style.cssText = 'position:fixed;opacity:0'; document.body.appendChild(t); t.select(); try { document.execCommand('copy'); } finally { t.remove(); } }
    if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(text).catch(old); else old();
  };
  function french() {
    var all = window.speechSynthesis ? speechSynthesis.getVoices() : [];
    return all.find(function (v) { return /^fr[-_]CA/i.test(v.lang); }) || all.find(function (v) { return /^fr/i.test(v.lang); }) || null;
  }
  N.voice = function (cb) {
    var v = french(); cb(v ? v.name : '');
    if (!v && window.speechSynthesis && speechSynthesis.addEventListener) speechSynthesis.addEventListener('voiceschanged', function () { var w = french(); if (w) cb(w.name); }, { once: true });
  };
  N.say = function (text) {
    var v = french(); if (!v) return;
    speechSynthesis.cancel(); var u = new SpeechSynthesisUtterance(text); u.voice = v; u.lang = v.lang; u.rate = 0.92; speechSynthesis.speak(u);
  };

  function db(mode, fn) {
    return new Promise(function (ok, no) {
      var r = indexedDB.open('ilnd-takes', 1);
      r.onupgradeneeded = function () { r.result.createObjectStore('takes', { keyPath: 'at' }); };
      r.onerror = function () { no(r.error); };
      r.onsuccess = function () {
        var t = r.result.transaction('takes', mode), q = fn(t.objectStore('takes'));
        t.oncomplete = function () { r.result.close(); ok(q && q.result); }; t.onerror = t.onabort = function () { r.result.close(); no(t.error); };
      };
    });
  }
  function clock(s) { s = Math.max(0, Math.round(s)); return Math.floor(s / 60) + ':' + ('0' + s % 60).slice(-2); }
  /* pauses, read from the loudness of the take itself: the longest quiet stretch between two sounds */
  function pauses(blob) {
    var AC = window.AudioContext || window.webkitAudioContext; if (!AC) return Promise.resolve(null);
    var ctx = new AC();
    return blob.arrayBuffer().then(function (b) { return ctx.decodeAudioData(b); }).then(function (a) {
      var d = a.getChannelData(0), step = Math.floor(a.sampleRate / 20), lev = [], top = 0;
      for (var i = 0; i + step <= d.length; i += step) { var s = 0; for (var j = 0; j < step; j += 4) s += d[i + j] * d[i + j]; s = Math.sqrt(s / (step / 4)); lev.push(s); top = Math.max(top, s); }
      ctx.close(); if (top < 0.004) return { quiet: true, length: a.duration };
      var cut = Math.max(0.0025, top * 0.08), run = 0, best = 0, bestAt = 0, begun = false, over = 0;
      lev.forEach(function (v, k) { if (v > cut) { if (begun && run > best) { best = run; bestAt = k - run; } if (begun && run >= 40) over++; begun = true; run = 0; } else run++; });
      return { length: a.duration, longest: best / 20, at: bestAt / 20, over: over };
    }).catch(function () { try { ctx.close(); } catch (e) {} return null; });
  }

  N.recorder = function (el, opt) {
    var fr = opt.lang === 'fr', limit = opt.limit, stream = null, rec = null, t0 = 0, tick = 0, dead = false, urls = [];
    function T(en, f) { return fr ? f : en; }
    function E(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
    function button(text, cls, fn) { var b = E('button', 'ui-btn ' + (cls || ''), text); b.type = 'button'; b.addEventListener('click', fn); return b; }
    el.setAttribute('data-il-skip', ''); el.replaceChildren();
    var view = E('video', 'live'), time = E('p', 'time', clock(limit)), bar = E('i'), track = E('div', 'track'), msg = E('p', 'muted'), acts = E('div', 'ui-row'), list = E('div', 'takes');
    view.muted = true; view.playsInline = true; view.hidden = true; track.appendChild(bar); msg.setAttribute('role', 'status');
    el.append(view, time, track, acts, msg, list);
    var can = !!(navigator.mediaDevices && navigator.mediaDevices.getUserMedia && window.MediaRecorder);
    function idle() {
      time.textContent = clock(limit); bar.style.width = '0'; el.classList.remove('on');
      acts.replaceChildren(button(T('Record my voice', 'Enregistrer ma voix'), 'primary', function () { begin(false); }), button(T('Record with the camera', 'Enregistrer avec la caméra'), '', function () { begin(true); }));
    }
    function free() { clearInterval(tick); if (stream) stream.getTracks().forEach(function (t) { t.stop(); }); stream = null; view.srcObject = null; view.hidden = true; }
    function begin(video) {
      msg.textContent = T('Your browser asks for permission. Nothing leaves this device.', 'Votre navigateur demande la permission. Rien ne quitte cet appareil.');
      navigator.mediaDevices.getUserMedia({ audio: true, video: video ? { width: { ideal: 960 }, height: { ideal: 540 }, facingMode: 'user' } : false }).then(function (s) {
        if (dead) { s.getTracks().forEach(function (t) { t.stop(); }); return; }
        stream = s; msg.textContent = '';
        if (video) { view.hidden = false; view.srcObject = s; view.play().catch(function () {}); }
        var type = (video ? ['video/webm;codecs=vp8,opus', 'video/webm', 'video/mp4'] : ['audio/webm;codecs=opus', 'audio/webm', 'audio/mp4']).find(function (m) { return MediaRecorder.isTypeSupported(m); }), parts = [];
        rec = new MediaRecorder(s, type ? { mimeType: type } : {});
        rec.ondataavailable = function (e) { if (e.data.size) parts.push(e.data); };
        rec.onstop = function () { var secs = (performance.now() - t0) / 1000, blob = new Blob(parts, { type: rec.mimeType || type }); rec = null; free(); if (!dead) { idle(); keep(blob, secs, video); } };
        rec.start(1000); t0 = performance.now(); el.classList.add('on');
        var stop = button(T('Stop', 'Arrêter'), 'primary', function () { if (rec) rec.stop(); }); acts.replaceChildren(stop); stop.focus();
        tick = setInterval(function () { var s2 = (performance.now() - t0) / 1000; time.textContent = clock(limit - s2); bar.style.width = Math.min(100, 100 * s2 / limit) + '%'; if (s2 >= limit && rec) rec.stop(); }, 200);
      }).catch(function (e) {
        free(); idle();
        msg.textContent = e.name === 'NotAllowedError' ? T('Permission refused. You can allow it in the address bar and try again.', "Permission refusée. Vous pouvez l'accorder dans la barre d'adresse et réessayer.")
          : e.name === 'NotFoundError' ? T('No microphone or camera found on this device.', 'Aucun micro ou aucune caméra sur cet appareil.') : T('The recording could not start: ', "L'enregistrement n'a pas pu commencer : ") + e.message;
      });
    }
    function keep(blob, secs, video) {
      var take = { at: Date.now(), blob: blob, secs: secs, video: video, limit: limit };
      msg.textContent = T('Listening for pauses...', 'Recherche des pauses...');
      pauses(blob).then(function (p) { take.pauses = p; return db('readwrite', function (s) { s.put(take); }).then(function () { return db('readonly', function (s) { return s.getAllKeys(); }); }).then(function (keys) {
        var old = keys.sort().slice(0, -3); if (old.length) return db('readwrite', function (s) { old.forEach(function (k) { s.delete(k); }); });
      }).catch(function () { take.loose = true; }).then(function () { msg.textContent = take.loose ? T('This browser would not keep the take. It is here until you leave the page.', "Ce navigateur n'a pas gardé la prise. Elle reste ici jusqu'à ce que vous quittiez la page.") : ''; return show(take.loose ? take : null); }); });
    }
    function show(loose) {
      return db('readonly', function (s) { return s.getAll(); }).catch(function () { return []; }).then(function (rows) {
        if (dead) return; if (loose) rows.push(loose);
        urls.forEach(URL.revokeObjectURL); urls = [];
        rows.sort(function (a, b) { return b.at - a.at; });
        list.replaceChildren(); if (!rows.length) return;
        list.appendChild(E('h2', '', T('Your takes on this device', 'Vos prises sur cet appareil')));
        rows.forEach(function (r) {
          var box = E('div', 'take'), url = URL.createObjectURL(r.blob), m = E(r.video ? 'video' : 'audio'), p = r.pauses, bits; urls.push(url);
          m.controls = true; m.src = url; m.playsInline = true; m.setAttribute('aria-label', T('Your take', 'Votre prise'));
          bits = [T('Length ', 'Durée ') + clock(r.secs) + T(' of ', ' sur ') + clock(r.limit)];
          if (p && p.quiet) bits.push(T('almost no sound: check the microphone', 'presque aucun son : vérifiez le micro'));
          else if (p) { bits.push(p.longest >= 0.5 ? T('longest pause ', 'plus longue pause ') + p.longest.toFixed(1).replace('.', fr ? ',' : '.') + ' s' + T(', at ', ', à ') + clock(p.at) : T('no real pause: try stopping after your number', 'aucune vraie pause : essayez de vous arrêter après votre chiffre')); }
          var del = button(T('Delete', 'Supprimer'), 'ghost sm', function () { db('readwrite', function (s) { s.delete(r.at); }).catch(function () {}).then(function () { show(); }); });
          var save = E('a', 'ui-btn ghost sm', T('Save the file', 'Enregistrer le fichier')); save.href = url; save.download = 'pitch.' + (/mp4/.test(r.blob.type) ? 'mp4' : 'webm');
          var row = E('div', 'ui-row'); row.append(save, del); box.append(m, E('p', 'small', bits.join(' · ')), row); list.appendChild(box);
        });
      });
    }
    if (can) idle(); else msg.textContent = T("This browser can't record. Try a recent Chrome, Edge, Firefox or Safari.", "Ce navigateur ne peut pas enregistrer. Essayez une version récente de Chrome, Edge, Firefox ou Safari.");
    show();
    return { limit: function (s) { limit = s; if (!rec) time.textContent = clock(limit); }, dispose: function () { dead = true; if (rec) { try { rec.stop(); } catch (e) {} } free(); urls.forEach(URL.revokeObjectURL); } };
  };
})();
