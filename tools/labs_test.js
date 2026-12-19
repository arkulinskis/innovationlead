// labs_test.js: checks the six Innovation Lead labs in theme/assets/px-labs.js without a browser.
// Every start state must fail, every documented passing state must pass, and the finance maths must be right.
// Run: node tools/labs_test.js
'use strict';
var path = require('path');
global.window = {};
require(path.join(__dirname, '..', 'theme', 'assets', 'px-labs.js'));
var T = window.PX.labTest, fails = 0, n = 0;
function ok(cond, msg) { n += 1; if (!cond) { fails += 1; console.log('FAIL ' + msg); } else console.log('ok   ' + msg); }
function near(a, b, tol, msg) { ok(a != null && Math.abs(a - b) <= tol, msg + ' (got ' + a + ', want ' + b + ')'); }

// ---- finance maths on a known example: -100 today, +60 a year for 2 years
var cf = [-100, 60, 60];
near(T.roiNpv(cf, 0.10), 4.1322, 1e-3, 'NPV at 10%');
near(T.roiIrr(cf), 0.130662, 1e-5, 'IRR by bisection');
near(T.roiNpv(cf, T.roiIrr(cf)), 0, 1e-6, 'NPV at the IRR is zero');
near(T.roiPayback(cf), 20, 1e-9, 'payback 20 months');
near(T.roiPayback([-100, 36, 60, 60]), 24.8, 1e-9, 'payback interpolated inside year 3 (month 24.8)');
ok(T.roiPayback([-100, 10, 10]) === null, 'no payback within horizon gives null');
ok(T.roiIrr([100, 10]) === null, 'IRR undefined when flows never change sign');
// the model's flows
var flows = T.roiFlows({ one: 450000, run: 120000, ben: 800000, ramp: 60, rate: 10, years: 3, risk: 20 });
ok(JSON.stringify(flows) === JSON.stringify([-450000, 264000, 520000, 520000]), 'ROI flows with ramp and risk: ' + JSON.stringify(flows));

// ---- roi
var rs = T.ROI.start(), rp = T.ROI.pass(), rms = T.roiModel(rs), rmp = T.roiModel(rp);
ok(!T.roiOk(rs), 'roi start fails (payback ' + rms.payback.toFixed(1) + ' mo, risk ' + rs.risk + '%)');
ok(T.roiOk(rp), 'roi pass passes (NPV ' + Math.round(rmp.npv) + ', IRR ' + (rmp.irr * 100).toFixed(1) + '%, payback ' + rmp.payback.toFixed(1) + ' mo)');
near(rmp.payback, 16.292, 1e-2, 'roi pass payback');
var cheat = T.ROI.pass(); cheat.rate = 6; ok(!T.roiOk(cheat), 'roi: lowering the discount rate below the hurdle fails');
cheat = T.ROI.pass(); cheat.ben = 1200000; ok(!T.roiOk(cheat), 'roi: unsupported benefit fails');

// ---- rfp
ok(!T.rfpOk(T.rfpModel(T.RFP.start())), 'rfp start fails');
var rfpm = T.rfpModel(T.RFP.pass());
ok(T.rfpOk(rfpm), 'rfp pass passes (tags ' + rfpm.tagsRight + '/12, bid score ' + rfpm.bidScore + ')');
ok(T.RFP.reqs.length === 12, 'rfp has 12 requirement lines');
var bid = T.RFP.pass(); bid.decision = 'bid'; ok(!T.rfpOk(T.rfpModel(bid)), 'rfp: bidding fails');
var two = T.RFP.pass(); two.tags[0] = 'nice'; two.tags[1] = 'must'; ok(T.rfpOk(T.rfpModel(two)), 'rfp: 10 of 12 tags still passes');
two.tags[2] = 'red'; ok(!T.rfpOk(T.rfpModel(two)), 'rfp: 9 of 12 tags fails');

// ---- triage
ok(!T.triOk(T.triModel(T.TRI.start())), 'triage start fails');
ok(T.triOk(T.triModel(T.TRI.pass())), 'triage pass passes');
var tr = T.TRI.pass(); tr.picks = [0, 7]; ok(!T.triOk(T.triModel(tr)), 'triage: picking dynamic pricing fails');
var rank = T.triModel(T.TRI.pass()).rank; ok(rank[0].i <= 1 && rank[1].i <= 1, 'triage: the truth ranks cases 1 and 2 first');

// ---- readiness
ok(!T.rdOk(T.rdModel(T.RD.start())), 'readiness start fails');
var rdm = T.rdModel(T.RD.pass());
ok(T.rdOk(rdm), 'readiness pass passes (level ' + rdm.level + ')');
var rd2 = T.RD.pass(); rd2.moves = ['gov', 'hire']; ok(!T.rdOk(T.rdModel(rd2)), 'readiness: wrong second move fails');

// ---- sevenr
var srs = T.srModel(T.SR.start());
ok(!T.srOk(srs), 'sevenr start fails (' + srs.right + '/8)');
var srp = T.srModel(T.SR.pass());
ok(T.srOk(srp) && srp.right === 8, 'sevenr pass passes (' + srp.right + '/8)');
var alt = T.SR.pass(); alt.picks[2] = 'replatform'; alt.picks[5] = 'rehost'; ok(T.srModel(alt).right === 8, 'sevenr accepts the debatable alternatives');

// ---- stake
ok(!T.stOk(T.stModel(T.ST.start())), 'stake start fails');
ok(T.stOk(T.stModel(T.ST.pass())), 'stake pass passes');
var sk = T.ST.pass(); sk.actions[5] = 'escalate'; ok(!T.stOk(T.stModel(sk)), 'stake: escalating over the sceptic fails');
sk = T.ST.pass(); sk.place[4] = 'hh'; sk.moves[4] = 'close'; ok(T.stOk(T.stModel(sk)) && T.stModel(sk).placed === 8, 'stake accepts the union rep in manage closely');

// ---- formatting
var en = T.fmt('en'), fr = T.fmt('fr');
ok(en.big(1200000) === '$1.2M' && en.money(40000) === '$40,000', 'EN money: ' + en.big(1200000) + ', ' + en.money(40000));
ok(fr.big(1200000) === '1,2 M$' && fr.money(40000) === '40 000 $', 'FR money: ' + fr.big(1200000) + ', ' + fr.money(40000));

console.log('\n' + (n - fails) + ' of ' + n + ' checks passed');
process.exit(fails ? 1 : 0);
