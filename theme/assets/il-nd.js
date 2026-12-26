/* il-nd.js: the workshop room in 3D (Components/Room). Five people around a table and the wall behind them, drawn from
   the simulator's own state; the same facts stand in words beside it.
   var room = ILND.room(el, state, onPick);  room.update(state);  room.dispose();
   state = { people: [{ id, name, mood: closed|quiet|neutral|lean }], wall: ["note", ...], left, minutes, speaker }
   Poses: closed = leaning back, arms folded, looking away. quiet = upright, eyes down, hands in the lap.
   neutral = forearms on the table. lean = forward, hands out. */
(function () {
  'use strict';
  var SEATS = [[-2.42, 0.3, 1.2], [-1.22, -1.24, 0.38], [0, -1.42, 0], [1.22, -1.24, -0.38], [2.42, 0.3, -1.2]];   // x, z, turn
  var LOOK = [ // skin, hair, top, hair style
    ['#c98e6b', '#3a2a22', '#5d7f78', 'bob'], ['#8a5a3c', '#1d1815', '#3f5f86', 'short'], ['#e2b595', '#a9a29a', '#8b5e4a', 'bun'],
    ['#b97a56', '#241c18', '#6f6a93', 'short'], ['#efc7a9', '#8a4b2a', '#7d8a4e', 'long']];
  var POSE = { // lean (rad, + = towards the table), head pitch, head yaw, then the hands in the body's own space (x mirrored for the left)
    closed: { lean: -0.2, pitch: -0.03, yaw: 0.5, fold: 1, hx: -0.13, hy: 0.98, hz: 0.27 },
    quiet: { lean: -0.03, pitch: 0.34, yaw: 0, fold: 0, hx: 0.1, hy: 0.68, hz: 0.34 },
    neutral: { lean: 0.05, pitch: 0.05, yaw: 0, fold: 0, hx: 0.17, hy: 0.86, hz: 0.52 },
    lean: { lean: 0.3, pitch: -0.12, yaw: 0, fold: 0, hx: 0.2, hy: 0.86, hz: 0.74 } };
  var KEYS = ['lean', 'pitch', 'yaw', 'fold', 'hx', 'hy', 'hz'];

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
      fov: 34, camera: [0, 2.5, 5.7], look: [0, 1.28, -0.7],
      build: function (ctx) {
        var T = ctx.THREE, S = ctx.scene, mats = {}, sphere = new T.SphereGeometry(1, 20, 14), tube = new T.CylinderGeometry(1, 1, 1, 12), cube = new T.BoxGeometry(1, 1, 1);
        function mat(hex, rough) { var k = hex + rough; return mats[k] || (mats[k] = new T.MeshStandardMaterial({ color: hex, roughness: rough == null ? 0.85 : rough })); }
        function mesh(geo, m, parent, x, y, z, sx, sy, sz) {
          var o = new T.Mesh(geo, m); o.position.set(x || 0, y || 0, z || 0); if (sx) o.scale.set(sx, sy, sz); (parent || S).add(o); return o;
        }
        var tint = { wall: new T.MeshStandardMaterial({ roughness: 0.95 }), board: new T.MeshStandardMaterial({ roughness: 0.7 }), frame: new T.MeshStandardMaterial({ roughness: 0.6 }),
          floor: new T.MeshStandardMaterial({ roughness: 1 }), chair: new T.MeshStandardMaterial({ roughness: 0.8 }), shade: new T.MeshBasicMaterial({ color: 0x000000, transparent: true, opacity: 0.13, depthWrite: false }) };
        var sky = new T.HemisphereLight(0xffffff, 0x8d8478, 1.7), sun = new T.DirectionalLight(0xfff2dc, 2.1), fill = new T.DirectionalLight(0xdfe8ff, 0.6);
        sun.position.set(-3.5, 6, 5); fill.position.set(4, 3, 4); S.add(sky, sun, fill);
        function theme() {
          var surface = ctx.color('--c-surface', '#fff'), dark = surface.r + surface.g + surface.b < 1;
          tint.wall.color.set(dark ? '#3b3730' : '#d9d5cb'); tint.board.color.set(dark ? '#d8d3c8' : '#fbfaf7'); tint.frame.color.set('#4a443b');
          tint.floor.color.set(dark ? '#2c2822' : '#bdb5a6'); tint.chair.color.set(dark ? '#57514a' : '#6b645a');
          sky.intensity = dark ? 1.6 : 1.8; sun.intensity = dark ? 2.1 : 2.1; tint.shade.opacity = dark ? 0.28 : 0.13;
        }
        theme();
        // the room
        mesh(cube, tint.wall, S, 0, 2.2, -2.45, 26, 5, 0.1); mesh(cube, tint.floor, S, 0, -0.05, 1, 26, 0.1, 8);
        mesh(cube, tint.frame, S, 0, 2.28, -2.37, 5.02, 1.2, 0.05); mesh(cube, tint.board, S, 0, 2.28, -2.33, 4.9, 1.08, 0.05);
        // the clock: the hand shows the minutes used
        var clock = new T.Group(); clock.position.set(3.1, 2.4, -2.36); S.add(clock);
        var rim = mesh(tube, tint.frame, clock, 0, 0, 0, 0.36, 0.06, 0.36), face = mesh(tube, tint.board, clock, 0, 0, 0.02, 0.32, 0.06, 0.32); rim.rotation.x = face.rotation.x = Math.PI / 2;
        for (var k = 0; k < 4; k++) { var a = k * Math.PI / 2; mesh(cube, tint.frame, clock, Math.sin(a) * 0.26, Math.cos(a) * 0.26, 0.06, k % 2 ? 0.07 : 0.025, k % 2 ? 0.025 : 0.07, 0.01); }
        var hand = new T.Group(); hand.position.z = 0.075; clock.add(hand); mesh(cube, mat('#b42318', 0.5), hand, 0, 0.11, 0, 0.028, 0.25, 0.01);
        // the table
        var oak = mat('#b98a56', 0.55); mesh(cube, oak, S, 0, 0.76, -0.02, 3.75, 0.07, 1.5);
        [-1.4, 1.4].forEach(function (x) { mesh(cube, tint.frame, S, x, 0.37, -0.02, 0.09, 0.72, 0.9); });
        mesh(cube, mat('#f4f1ea'), S, -0.55, 0.803, 0.35, 0.3, 0.008, 0.42).rotation.y = 0.2; mesh(cube, mat('#f4f1ea'), S, 0.85, 0.803, -0.2, 0.3, 0.008, 0.42).rotation.y = -0.3;
        [[-1.35, 0.42], [0.35, -0.4], [1.5, 0.3]].forEach(function (p) { mesh(tube, mat('#e9e4d8', 0.4), S, p[0], 0.85, p[1], 0.045, 0.11, 0.045); });
        // you, at the near end: an open notebook and a pen
        mesh(cube, mat('#26241f'), S, 0.12, 0.803, 0.52, 0.5, 0.012, 0.3); mesh(cube, mat('#ffffff'), S, 0.12, 0.812, 0.52, 0.46, 0.01, 0.26); mesh(tube, mat('#f2b705', 0.4), S, 0.47, 0.81, 0.5, 0.012, 0.24, 0.012).rotation.set(Math.PI / 2, 0, 0.5);
        var marker = mesh(new T.ConeGeometry(0.075, 0.13, 4), new T.MeshBasicMaterial({ color: '#f2b705' }), S, 0, 1.6, 0); marker.rotation.x = Math.PI; marker.visible = false;   // over whoever spoke last

        var up = new T.Vector3(0, 1, 0), v = new T.Vector3();
        function limb(m, a, b, r) { v.subVectors(b, a); var d = v.length(); m.position.addVectors(a, b).multiplyScalar(0.5); m.scale.set(r, d, r); m.quaternion.setFromUnitVectors(up, v.divideScalar(d || 1)); }
        function person(p, i) {
          var L = LOOK[i % LOOK.length], seat = SEATS[i], g = new T.Group(); g.position.set(seat[0], 0, seat[1]); g.rotation.y = seat[2]; S.add(g);
          var skin = mat(L[0], 0.7), top = mat(L[2]), hair = mat(L[1], 0.9), dark = mat('#38342e');
          mesh(new T.CircleGeometry(0.46, 24), tint.shade, g, 0, 0.006, 0.05).rotation.x = -Math.PI / 2;
          mesh(cube, tint.chair, g, 0, 0.44, 0, 0.5, 0.06, 0.48); mesh(cube, tint.chair, g, 0, 0.8, -0.27, 0.46, 0.44, 0.05); var side = i === 0 || i === 4; if (side) mesh(tube, tint.frame, g, 0, 0.22, 0, 0.035, 0.44, 0.035);
          [-0.1, 0.1].forEach(function (x) {
            limb(mesh(tube, dark, g), new T.Vector3(x, 0.54, 0), new T.Vector3(x * 1.2, 0.53, 0.42), 0.078);
            if (side) limb(mesh(tube, dark, g), new T.Vector3(x * 1.2, 0.53, 0.42), new T.Vector3(x * 1.2, 0.06, 0.4), 0.062); });
          var body = new T.Group(); body.position.set(0, 0.5, -0.03); g.add(body);
          mesh(sphere, top, body, 0, 0.08, 0, 0.19, 0.15, 0.145); mesh(new T.CylinderGeometry(0.2, 0.17, 0.42, 18), top, body, 0, 0.26, 0, 1, 1, 0.68); mesh(sphere, top, body, 0, 0.46, 0, 0.215, 0.085, 0.135);
          mesh(tube, skin, body, 0, 0.56, 0.005, 0.052, 0.12, 0.052);
          var head = new T.Group(); head.position.set(0, 0.7, 0.02); body.add(head);
          mesh(sphere, skin, head, 0, 0.02, 0, 0.108, 0.137, 0.118); mesh(sphere, skin, head, 0, 0, 0.115, 0.017, 0.024, 0.022);
          [-0.041, 0.041].forEach(function (x) { mesh(sphere, mat('#1d1815', 0.4), head, x, 0.032, 0.107, 0.0115, 0.0145, 0.008); });
          mesh(new T.SphereGeometry(1, 20, 12, 0, Math.PI * 2, 0, Math.PI * 0.52), hair, head, 0, 0.045, -0.016, 0.121, 0.125, 0.127).rotation.x = -0.3;
          if (L[3] !== 'short') mesh(sphere, hair, head, 0, L[3] === 'long' ? -0.07 : 0, -0.062, 0.12, L[3] === 'long' ? 0.19 : 0.14, 0.082);
          if (L[3] === 'bun') mesh(sphere, hair, head, 0, 0.15, -0.09, 0.055, 0.055, 0.055);
          var arms = [-1, 1].map(function (s) { return { s: s, upper: mesh(tube, top, g), fore: mesh(tube, top, g), elbow: mesh(sphere, top, g, 0, 0, 0, 0.05, 0.05, 0.05), hand: mesh(sphere, skin, g, 0, 0, 0, 0.042, 0.06, 0.03) }; });
          g.traverse(function (o) { if (o.isMesh) o.userData.person = p.id; });
          ctx.pickables.push(g);
          return { id: p.id, g: g, body: body, head: head, arms: arms, now: null, goal: POSE[p.mood] || POSE.neutral, turn: seat[2], phase: i * 1.7 };
        }
        var folk = state.people.map(person), sh = new T.Vector3(), hd = new T.Vector3(), el2 = new T.Vector3(), tmp = new T.Vector3(), out = new T.Vector3();
        function pose(f, t) {
          var n = f.now, breath = t == null ? 0 : Math.sin(t * 1.5 + f.phase) * 0.006;
          f.body.rotation.x = n.lean + breath; f.body.updateMatrix();
          f.head.rotation.set(n.pitch - n.lean * 0.6, n.yaw - f.turn * 0.25 * (1 - Math.min(1, Math.abs(n.yaw) * 2)), 0);
          f.arms.forEach(function (a) {
            sh.set(a.s * 0.205, 0.44, 0).applyMatrix4(f.body.matrix);
            if (n.fold > 0.5) hd.set(-a.s * 0.13, n.hy + a.s * 0.035, n.hz + a.s * 0.02); else hd.set(a.s * n.hx, n.hy, n.hz);
            var U = 0.27, F = 0.27; tmp.subVectors(hd, sh); var d = Math.min(tmp.length(), U + F - 0.005); tmp.normalize(); hd.copy(sh).addScaledVector(tmp, d);
            var along = (U * U - F * F + d * d) / (2 * d), h = Math.sqrt(Math.max(0, U * U - along * along));
            out.set(a.s * (n.fold > 0.5 ? 0.55 : 0.5), -1, n.fold > 0.5 ? 0.25 : -0.35); out.addScaledVector(tmp, -out.dot(tmp)).normalize();
            el2.copy(sh).addScaledVector(tmp, along).addScaledVector(out, h);
            limb(a.upper, sh, el2, 0.05); limb(a.fore, el2, hd, 0.04); a.elbow.position.copy(el2);
            a.hand.quaternion.copy(a.fore.quaternion); tmp.subVectors(hd, el2).normalize(); a.hand.position.copy(hd).addScaledVector(tmp, 0.045);   // the hand continues the forearm
          });
        }
        var notes = [], used = 0, usedNow = 0, noteGeo = new T.PlaneGeometry(0.62, 0.62);
        function apply(s, jump) {
          s.people.forEach(function (p, i) { var f = folk[i]; if (!f) return; f.goal = POSE[p.mood] || POSE.neutral; if (jump || !f.now) f.now = Object.assign({}, f.goal); });
          while (notes.length > s.wall.length) { var gone = notes.pop(); S.remove(gone); gone.material.map.dispose(); gone.material.dispose(); }
          for (var i = notes.length; i < s.wall.length; i++) {
            var m = new T.Mesh(noteGeo, new T.MeshStandardMaterial({ map: noteTexture(T, s.wall[i]), roughness: 0.9 }));
            m.userData.home = [-1.98 + i * 0.66, 2.28 + (i % 2 ? -0.1 : 0.1), -2.29]; m.userData.age = jump ? 1 : 0; m.rotation.z = (i % 3 - 1) * 0.045; S.add(m); notes.push(m);
          }
          used = (s.minutes - s.left) / s.minutes; if (jump) usedNow = used;
          var who = folk.find(function (f) { return f.id === s.speaker; }); marker.visible = !!who; if (who) marker.position.set(who.g.position.x, 1.57, who.g.position.z);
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
          resize: function (w, h) { var r = w / h, z = r < 1.75 ? 5.7 * Math.min(1.9, 1.75 / r) : 5.7; ctx.camera.position.set(0, 2.5 + (z - 5.7) * 0.12, z); ctx.camera.lookAt(0, 1.28, -0.7); },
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
