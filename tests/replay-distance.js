// 用 HC-SR04 實機錄下的原始讀值，重播機器人啾啾的判斷規則
// 用法：node tests/replay-distance.js
//
// 資料來源：tests/data/airdrum-2026-12-01/，2026-12-01 空氣鼓原型在 AMB82-MINI 上的實測紀錄
//   和本作品不同的地方：HC-SR04 接 3.3V（本作品接 5V 加分壓）、腳位 D2/D1、每 70 毫秒量一次
//   換算公式 微秒 × 0.0343 ÷ 2，和本作品的 微秒 ÷ 58 差 0.5%，30 公分時約 0.15 公分
//
// 規則照抄 Final_HCSR04_Touch/DistanceLogic.h，開頭先跑一次和 tests/distance_logic.test.cpp 相同的案例，
// 確認兩邊一致才重播
'use strict';
const fs = require('fs');
const path = require('path');

// ===== 規則，與 DistanceLogic.h 相同 =====
const MIN_CM = 2, MAX_CM = 400;
const CLOSE_CM = 25, CLOSE_CLEAR_CM = 30, CLOSE_MS = 5000;
const SEAT_CM = 120, AWAY_MS = 10000;
const WAVE_FAR_CM = 40, WAVE_NEAR_CM = 10, WAVE_LEAVE_CM = 20, WAVE_IN_MS = 1000, WAVE_OUT_MS = 1500;
const TOUCH_MS = 50;
const valid = cm => cm >= MIN_CM && cm <= MAX_CM;

class Median5 {
  constructor() { this.v = [0, 0, 0, 0, 0]; this.count = 0; this.next = 0; }
  push(cm) { this.v[this.next] = cm; this.next = (this.next + 1) % 5; if (this.count < 5) ++this.count; }
  value() {
    const s = this.v.slice(0, this.count).filter(valid).sort((a, b) => a - b);
    return s.length < 3 ? -1 : s[Math.floor(s.length / 2)];
  }
}

class Monitor {
  constructor() {
    Object.assign(this, { tooClose: false, present: false, touched: false, closeSince: 0, lastSeat: 0, farAt: 0, nearAt: 0,
      touchSince: 0, closing: false, hasFar: false, armed: false, touchHigh: false, started: false, waves: 0, touches: 0 });
  }
  update(cm, touchPin, now) {
    const e = { closeStart: false, closeEnd: false, wave: false, touch: false, leave: false, back: false };
    const ok = valid(cm);
    if (!this.started) { this.started = true; this.lastSeat = now; }
    if (ok && cm < CLOSE_CM) {
      if (!this.closing) { this.closing = true; this.closeSince = now; }
      if (!this.tooClose && now - this.closeSince >= CLOSE_MS) { this.tooClose = true; e.closeStart = true; }
    } else {
      this.closing = false;
      if (this.tooClose && ok && cm >= CLOSE_CLEAR_CM) { this.tooClose = false; e.closeEnd = true; }
    }
    if (ok && cm <= SEAT_CM) {
      this.lastSeat = now;
      if (!this.present) { this.present = true; e.back = true; }
    } else if (this.present && now - this.lastSeat > AWAY_MS) {
      this.present = false; e.leave = true;
    }
    if (ok && cm >= WAVE_FAR_CM) { this.hasFar = true; this.farAt = now; }
    if (ok && cm <= WAVE_NEAR_CM && this.hasFar && now - this.farAt <= WAVE_IN_MS && !this.armed) { this.armed = true; this.nearAt = now; }
    if (this.armed) {
      if (ok && cm >= WAVE_LEAVE_CM) { this.armed = false; this.hasFar = false; e.wave = true; ++this.waves; }
      else if (now - this.nearAt > WAVE_OUT_MS) this.armed = false;
    }
    if (touchPin) {
      if (!this.touchHigh) { this.touchHigh = true; this.touchSince = now; }
      if (!this.touched && now - this.touchSince >= TOUCH_MS) { this.touched = true; e.touch = true; ++this.touches; }
    } else { this.touchHigh = false; this.touched = false; }
    return e;
  }
}

// ===== 先確認和 C++ 版一致：tests/distance_logic.test.cpp 的同樣案例 =====
function selfCheck() {
  const run = (m, cm, from, to, touch = false) => { for (let t = from; t <= to; t += 100) m.update(cm, touch, t); return m; };
  const med = (...a) => { const m = new Median5(); a.forEach(x => m.push(x)); return m.value(); };
  const wave = (far, near, nearMs, after) => {
    let m = run(new Monitor(), far, 0, 1000); m = run(m, near, 1100, 1100 + nearMs); return run(m, after, 1200 + nearMs, 1600 + nearMs).waves;
  };
  const cases = [
    [med(30, 31, 300, 29, 30) === 30, 'one spike is ignored'],
    [med(30, -1, 31, -1, 29) === 30, 'lost echoes are skipped'],
    [med(30, -1, -1, -1, 29) < 0, 'too few valid readings'],
    [!run(new Monitor(), 20, 0, 4800).tooClose, 'under 5 s'],
    [run(new Monitor(), 20, 0, 5100).tooClose, '5 s under 25 cm'],
    [run(run(new Monitor(), 20, 0, 5100), 27, 5200, 8000).tooClose, '27 cm does not clear'],
    [!run(run(new Monitor(), 20, 0, 5100), 40, 5200, 5400).tooClose, '40 cm clears'],
    [!run(run(run(new Monitor(), 20, 0, 3000), 50, 3100, 3200), 20, 3300, 7000).tooClose, 'lean back restarts'],
    [run(run(new Monitor(), 60, 0, 1000), -1, 1100, 10900).present, 'short loss keeps seat'],
    [!run(run(new Monitor(), 60, 0, 1000), -1, 1100, 11200).present, 'over 10 s is away'],
    [wave(60, 8, 300, 60) === 1, 'quick wave'],
    [wave(30, 8, 300, 60) === 0, 'start too close'],
    [wave(60, 8, 2000, 60) === 0, 'stay too long'],
    [wave(60, 15, 300, 60) === 0, 'not close enough'],
    [run(new Monitor(), 60, 0, 300, true).touches === 1, 'hold counts once'],
  ];
  const bad = cases.filter(c => !c[0]);
  if (bad.length) { console.error('規則和 C++ 版不一致：', bad.map(c => c[1])); process.exit(1); }
  return cases.length;
}

// ===== 讀資料 =====
const dataDir = path.join(__dirname, 'data', 'airdrum-2026-12-01');
function load(name) {
  const d = JSON.parse(fs.readFileSync(path.join(dataDir, name), 'utf8'));
  const raw = d.records.filter(r => !r.ev).map(r => ({ t: Date.parse(r.t), cm: r.cm }));
  const t0 = raw[0].t;
  return raw.map(r => ({ s: (r.t - t0) / 1000, ms: r.t - t0, cm: r.cm }));
}

// 照韌體流程：原始讀值 → 中位數濾波 → 規則，記下每個事件
function replay(raw, from = 0, to = Infinity) {
  const f = new Median5(), m = new Monitor(), events = [];
  const names = { closeStart: 'TOO_CLOSE', closeEnd: 'CLOSE_CLEAR', wave: 'WAVE', touch: 'TOUCH', leave: 'LEAVE', back: 'BACK' };
  const smooth = [];
  for (const r of raw) {
    if (r.s < from || r.s >= to) continue;
    f.push(r.cm);
    const cm = f.value();
    smooth.push({ s: r.s, raw: r.cm, cm });
    const e = m.update(cm, false, r.ms);
    for (const k of Object.keys(names)) if (e[k]) events.push({ s: +r.s.toFixed(1), name: names[k], cm });
  }
  return { events, smooth, monitor: m };
}

const stats = v => {
  const n = v.length, mean = v.reduce((a, b) => a + b, 0) / n;
  const sd = Math.sqrt(v.reduce((a, b) => a + (b - mean) ** 2, 0) / n);
  const s = [...v].sort((a, b) => a - b);
  return { n, mean, sd, median: s[Math.floor(n / 2)], min: s[0], max: s[n - 1] };
};
const r1 = x => Math.round(x * 10) / 10, r2 = x => Math.round(x * 100) / 100;

// ===== 測試 =====
const checked = selfCheck();
console.log(`規則一致性：${checked} 個案例和 C++ 版結果相同\n`);
const session = load('session_ABC.json');
const results = [];
const expect = (cond, test, expected, actual, ok) => results.push({ cond, test, expected, actual, ok: ok ? '是' : '否' });

// 一、距離準確度：書本正對感測器，捲尺量好距離。區段依讀值穩定的時間切出
console.log('一、距離準確度（原始讀值與中位數濾波後）');
const { smooth } = replay(session);
for (const [actual, from, to] of [[10, 96.9, 105.8], [20, 107.9, 118.2], [30, 118.7, 135.3]]) {
  const seg = smooth.filter(x => x.s >= from && x.s < to);
  const raw = seg.map(x => x.raw).filter(valid), filt = seg.map(x => x.cm).filter(valid);
  const a = stats(raw), b = stats(filt);
  const within = raw.filter(x => Math.abs(x - actual) <= 1).length / raw.length;
  const fWithin = filt.filter(x => Math.abs(x - actual) <= 1).length / filt.length;
  console.log(`  ${actual} cm：${a.n} 筆，有效 ${seg.length ? Math.round(raw.length / seg.length * 100) : 0}%，平均 ${r2(a.mean)}，標準差 ${r2(a.sd)}，` +
    `範圍 ${a.min}～${a.max}，誤差 ${r2(a.mean - actual)}，±1 cm 內 ${r1(within * 100)}%`);
  console.log(`         濾波後 範圍 ${b.min}～${b.max}，標準差 ${r2(b.sd)}，±1 cm 內 ${r1(fWithin * 100)}%`);
  expect('距離準確度', `${actual} 公分 書本 正對`, '平均誤差 1 公分內',
    `${a.n} 筆，平均 ${r2(a.mean)} 公分，誤差 ${r2(a.mean - actual)}，標準差 ${r2(a.sd)}，原始 ${a.min}～${a.max}，濾波後 ${b.min}～${b.max}`,
    Math.abs(a.mean - actual) <= 1);
}

// 二、整段重播：空場景、書本 10/20/30 公分、手指與手掌
const all = replay(session);
console.log(`\n二、整段 ${r1(session[session.length - 1].s)} 秒重播，事件：`);
console.log('  ' + all.events.map(e => `${e.s}s ${e.name}`).join('、'));

const inRange = (from, to, name) => all.events.filter(e => e.s >= from && e.s < to && e.name === name);
// 空場景 0～73 秒：前方沒有東西，不該有任何事件
const empty = all.events.filter(e => e.s < 73);
expect('無人', '前方沒有物體 73 秒', '沒有任何事件', empty.length ? empty.map(e => e.name).join('、') : '沒有任何事件', empty.length === 0);
// 書本 10 公分→20 公分：小於 25 公分持續超過 5 秒，要提醒一次
const close1 = inRange(94, 118.3, 'TOO_CLOSE');
expect('坐太近', '書本 10 公分 → 20 公分 共約 23 秒', '約 5 秒後 TOO_CLOSE 一次',
  close1.length ? `${close1.map(e => e.s).join('、')} 秒 TOO_CLOSE，共 ${close1.length} 次` : '沒有提醒', close1.length === 1);
// 移到 30 公分：解除
const clear1 = inRange(118, 136, 'CLOSE_CLEAR');
expect('坐太近', '書本移到 30 公分', '解除提醒 CLOSE_CLEAR', clear1.length ? `${clear1[0].s} 秒 CLOSE_CLEAR` : '沒有解除', clear1.length === 1);
// 25.2 公分停 15 秒（183～197 秒）：剛好在門檻外，不該提醒
const edge = all.events.filter(e => e.s >= 182 && e.s < 198 && e.name === 'TOO_CLOSE');
expect('坐太近', '物體停在 25.2 公分約 15 秒', '不提醒（門檻 25 公分）', edge.length ? `${edge[0].s} 秒 TOO_CLOSE` : '沒有提醒', edge.length === 0);
// 手掌在 13～23 公分連續敲約 14 秒，敲擊之間手會短暫抬到 30 公分外
// 依規則：每次在 25 公分內連續滿 5 秒提醒，濾波後回到 30 公分外就解除
const close2 = inRange(215, 232, 'TOO_CLOSE');
const clear2 = inRange(215, 240, 'CLOSE_CLEAR');
const lifts = all.smooth.filter((x, i, a) => x.s >= 215 && x.s < 232 && x.cm >= CLOSE_CLEAR_CM && i > 0 && a[i - 1].cm < CLOSE_CLEAR_CM);
const firstIn = all.smooth.find(x => x.s >= 215 && valid(x.cm) && x.cm < CLOSE_CM);
const gaps = close2.map(e => {
  const start = [firstIn, ...all.smooth.filter(x => x.s >= 215 && x.s < e.s && valid(x.cm) && x.cm >= CLOSE_CM)].pop();
  return r1(e.s - start.s);
});
expect('坐太近', '手掌在 13～23 公分連續敲約 14 秒，敲擊之間會短暫抬起', '連續 5 秒在 25 公分內才提醒，抬到 30 公分外解除',
  `${close2.map((e, i) => `${e.s} 秒 TOO_CLOSE（連續 ${gaps[i]} 秒）`).join('、') || '沒有提醒'}，` +
  `${clear2.map(e => e.s + ' 秒 CLOSE_CLEAR').join('、') || '沒有解除'}，濾波後抬到 30 公分外 ${lifts.length} 次`,
  close2.length >= 1 && gaps.every(g => g >= 5) && clear2.length === close2.length);
// 在座：書本與手出現時在座
const back = all.events.filter(e => e.name === 'BACK');
expect('在座', '前方從空的到有物體', '出現物體時 BACK 一次', back.map(e => `${e.s} 秒 BACK`).join('、') || '沒有', back.length === 1 && back[0].s >= 72 && back[0].s < 76);

// 三、手指快速伸入再收回（204～214 秒，背景 43 公分，手指 5.6～12.4 公分），看揮手偵測
const fingerWaves = inRange(199, 215, 'WAVE');
const fingerRaw = session.filter(x => x.s >= 199 && x.s < 215);
// 一次伸入時回波偶爾會跳回背景，相隔 0.4 秒內的近距離讀值算同一次
const dips = [];
for (const x of fingerRaw) {
  if (!(valid(x.cm) && x.cm <= 15)) continue;
  const last = dips[dips.length - 1];
  if (last && x.s - last.end < 0.4) { last.end = x.s; last.n++; } else dips.push({ start: x.s, end: x.s, n: 1 });
}
const matched = dips.filter(d => fingerWaves.some(w => w.s >= d.start && w.s <= d.end + 1.5)).length;
const spacing = fingerWaves.slice(1).map((w, i) => r1(w.s - fingerWaves[i].s));
console.log(`\n三、手指伸入 ${dips.length} 次（${dips.map(d => d.start.toFixed(1)).join(',')} 秒），揮手 ${fingerWaves.length} 次，間隔 ${spacing.join(',')} 秒`);
expect('揮手', `手指從 43 公分背景快速伸入到 5.6～12.4 公分再收回，讀值看出 ${dips.length} 次`, '每次算一次 WAVE',
  `偵測到 ${fingerWaves.length} 次，對上 ${matched} 次伸入，間隔 ${Math.min(...spacing)}～${Math.max(...spacing)} 秒`,
  fingerWaves.length === dips.length && matched === dips.length);

// 四、靜止物體 60 秒，兩次錄製
for (const [file, label] of [['static_before.json', '第 1 次'], ['static_after.json', '第 2 次']]) {
  const raw = load(file);
  const r = replay(raw);
  const v = raw.map(x => x.cm).filter(valid);
  const bad = r.events.filter(e => e.name !== 'BACK');
  console.log(`\n四、靜止物體${label}：${raw.length} 筆，讀值 ${Math.min(...v)}～${Math.max(...v)} 公分，事件 ${r.events.map(e => e.s + 's ' + e.name).join('、')}`);
  expect('靜止物體', `${label} 60 秒，固定物 ${Math.min(...v)}～${Math.max(...v)} 公分跳動`, '只有開頭 BACK，不誤報坐太近與揮手，不誤判離開',
    bad.length ? bad.map(e => `${e.s} 秒 ${e.name}`).join('、') : `只有開頭 BACK，在座維持 60 秒`, bad.length === 0);
}

// ===== 輸出 =====
const out = path.join(__dirname, '..', '期末_重播測試結果.csv');
const head = ['條件', '測試', '預期', '實際', '是否符合預期'];
const esc = s => `"${String(s).replace(/"/g, '""')}"`;
fs.writeFileSync(out, '﻿' + [head.join(','), ...results.map(r => [r.cond, r.test, r.expected, r.actual, r.ok].map(esc).join(','))].join('\r\n'), 'utf8');
console.log('\n結果：');
for (const r of results) console.log(`  [${r.ok}] ${r.cond}｜${r.test}｜${r.actual}`);
console.log(`\n${results.filter(r => r.ok === '是').length} / ${results.length} 符合預期，存到 ${out}`);
