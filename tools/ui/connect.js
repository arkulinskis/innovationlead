/* Lessons in games (server_code/PlayAlong.py), for real: a game asks for a code, the player signs in on #connect/<code> and says
   yes, the game gets its key, the lesson list and a lesson whose recording plays (with the real voice_key); then the profile page
   lists the game and disconnects it, and the key is dead. Resolves to {ok, log}. */
(async function () {
  const log = [], $ = (s) => document.querySelector(s), $$ = (s) => Array.from(document.querySelectorAll(s));
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const ok = (c, m) => { if (!c) throw new Error('FAILED: ' + m); log.push('ok   ' + m); };
  const seen = (s, re) => $$(s).find((e) => e.getClientRects().length && re.test(e.textContent));
  async function until(fn, what, ms) { const end = Date.now() + (ms || 40000); while (Date.now() < end) { try { const v = fn(); if (v) return v; } catch (e) {} await sleep(120); } throw new Error('timed out waiting for: ' + what); }
  function type(i, v) { i.focus(); i.value = v; i.dispatchEvent(new Event('input', { bubbles: true })); i.dispatchEvent(new Event('change', { bubbles: true })); }
  const ask = (path, q) => fetch('/_/api/play/' + path, { method: 'POST', headers: { 'Content-Type': 'text/plain' }, body: JSON.stringify(q) }).then((r) => { if (!r.ok) throw new Error(path + ' ' + r.status); return r.json(); });
  try {
    const st = await ask('start', { app: 'cityfuntime' });
    ok(/^\w{4}-\w{4}$/.test(st.code), 'the game gets a code');
    location.hash = st.page;
    await until(() => window.UI_READY && $$('.au-card input').length >= 2, 'signed out: the sign-in page first');
    seen('.ui-seg button', /Create account/).click(); await sleep(400);
    const inputs = $$('.au-card input[type=text], .au-card input[type=email], .au-card input[type=password]').filter((i) => i.offsetParent);
    type(inputs[0], 'Pat Player'); type(inputs[1], 'pat' + Date.now() + '@example.com'); type(inputs[2], 'Kq7-listen-2026');
    const tick = $('.au-card input[type=checkbox]'); if (tick && !tick.checked) tick.click();
    seen('.anvil-role-btn-block button', /Create account/).click();
    await until(() => location.hash === st.page && seen('.cn-card button', /^Connect$/), 'back on the connect page after signing up');
    ok($('.cn-code').textContent === st.code && /City Fun Time/.test($('.cn-card').textContent), 'it names the game and shows the same code');
    ok((await ask('claim', { secret: st.secret })).status === 'waiting', 'nothing happens before the player says yes');
    window.CN_SHOT = true; await sleep(window.CN_WAIT || 0);
    seen('.cn-card button', /^Connect$/).click();
    await until(() => /Connected/.test($('.cn-card').textContent), 'connected');
    const key = (await ask('claim', { secret: st.secret })).key;
    ok(key, 'the game gets its key');
    const l = await ask('lessons', { key });
    ok(l.ok && l.lessons.length > 300 && l.name === 'Pat Player', 'the list: ' + l.lessons.length + ' lessons');
    const one = await ask('lesson', { key, id: l.lessons[1].id });
    if (one.why === 'setup') log.push('skip the recording (no voice_key on this PC)');
    else { const r = await fetch(one.url, { headers: { Range: 'bytes=0-999' } }); ok(r.ok && /audio/.test(r.headers.get('content-type')), 'the signed recording plays (' + r.status + '), ' + one.says.length + ' captions'); }
    location.hash = '#profile';
    const off = await until(() => location.hash === '#profile' && window.UI_READY && seen('.gm-row button', /Disconnect/), 'the game is on the profile page');
    off.click();
    await until(() => !$('.gm-row'), 'disconnected');
    ok((await ask('lessons', { key })).why === 'key', 'the key is dead at once');
    return { ok: true, log };
  } catch (e) { return { ok: false, log: log.concat('FAILED ' + e.message + ' at ' + location.hash) }; }
})()
