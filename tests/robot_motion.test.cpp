#include "../Final_HCSR04_Touch/RobotMotion.h"
using namespace RobotMotion;
using DistanceLogic::Events;

// 編譯時直接檢查，失敗就不會通過

// 原地動作左轉右轉時間相同，做完面向原本的方向
constexpr int turnBalance(Action a)
{
    int sum = 0;
    for (uint8_t i = 0; stepOf(a, i).ms; ++i) {
        if (stepOf(a, i).move == LEFT) sum -= stepOf(a, i).ms;
        if (stepOf(a, i).move == RIGHT) sum += stepOf(a, i).ms;
    }
    return sum;
}
static_assert(turnBalance(HAPPY) == 0 && turnBalance(HELLO) == 0 && turnBalance(WARN) == 0, "in-place actions end facing the user");

// 放在書桌上：動作只有原地左右轉，不會前進後退
constexpr bool inPlace(Action a)
{
    for (uint8_t i = 0; stepOf(a, i).ms; ++i)
        if (stepOf(a, i).move == FORWARD || stepOf(a, i).move == BACK) return false;
    return true;
}
static_assert(inPlace(HAPPY) && inPlace(HELLO) && inPlace(WARN), "the desk robot never drives forward or back");

// 模擬：每 100 毫秒一次，給定觸摸與事件，回傳最後的 Brain
struct Sim {
    Brain b{};
    Move last = STOP;
    int moves[5]{};  // 每種動作出現的次數，用來檢查有沒有動
    constexpr void run(uint32_t from, uint32_t to, bool touch, Events e = Events{})
    {
        for (uint32_t t = from; t <= to; t += 100) {
            last = b.update(e, touch, t);
            ++moves[last];
            e = Events{};  // 事件只在第一次 update 出現
        }
    }
};
constexpr Events waveEvent() { Events e{}; e.wave = true; return e; }
constexpr Events closeEvent() { Events e{}; e.closeStart = true; return e; }

// 沒有事件就不動
constexpr Sim quiet() { Sim s{}; s.run(0, 3000, false); return s; }
static_assert(quiet().last == STOP && quiet().moves[STOP] == 31, "nothing happens, no wheel moves");

// 摸頭：放開時開始扭，做完停下
constexpr Sim pat() { Sim s{}; s.run(0, 300, true); s.run(400, 600, false); return s; }
static_assert(pat().b.action == HAPPY, "a pat starts the happy wiggle");
constexpr Sim patDone() { Sim s = pat(); s.run(700, 2500, false); return s; }
static_assert(patDone().b.action == NONE && patDone().last == STOP && patDone().moves[LEFT] == patDone().moves[RIGHT],
              "wiggle finishes and stops, as much left as right");

// 按住頭很久再放開，也只是扭一下，不會往前走
constexpr Sim longHold() { Sim s{}; s.run(0, 3000, true); s.run(3100, 6000, false); return s; }
static_assert(longHold().moves[FORWARD] == 0 && longHold().moves[BACK] == 0 && longHold().moves[LEFT] > 0 && longHold().last == STOP,
              "holding the head never makes it drive away");

// 揮手打招呼、坐太近搖頭提醒
constexpr Sim hello() { Sim s{}; s.run(0, 0, false, waveEvent()); return s; }
static_assert(hello().b.action == HELLO && hello().last == RIGHT, "wave makes it turn to say hello");
constexpr Sim warn() { Sim s{}; s.run(0, 0, false, closeEvent()); return s; }
static_assert(warn().b.action == WARN && warn().last == LEFT, "too close makes it shake");

// 扭到一半發生坐太近，做完冷卻後補做提醒；動作剛做完的揮手不理會
constexpr Sim queued() { Sim s = pat(); s.run(700, 700, false, closeEvent()); s.run(800, 3500, false); return s; }
static_assert(queued().moves[STOP] > 0 && queued().b.cooling, "warn waits for the wiggle to finish");
constexpr Sim queuedWarn() { Sim s = pat(); s.run(700, 700, false, closeEvent()); s.run(800, 2400, false); return s; }
static_assert(queuedWarn().b.action == WARN, "the warning still happens after the wiggle");
// 扭完是 1.6 秒，0.2 秒後揮手不理會，冷卻結束後揮手才打招呼
constexpr Sim ignoredWave() { Sim s = pat(); s.run(700, 1700, false); s.run(1800, 1800, false, waveEvent()); return s; }
static_assert(ignoredWave().b.action == NONE, "a wave right after an action is ignored");
constexpr Sim laterWave() { Sim s = pat(); s.run(700, 2400, false); s.run(2500, 2500, false, waveEvent()); return s; }
static_assert(laterWave().b.action == HELLO, "a wave after the cooldown says hello");

constexpr bool stopLocks() {
    Controller c{};
    c.update(waveEvent(), false, 0);
    c.update(closeEvent(), true, 100);
    c.lock();
    c.test(FORWARD, 200);
    if (c.update(waveEvent(), true, 200) != STOP || c.update(closeEvent(), false, 4000) != STOP) return false;
    c.resume();
    return c.update(Events{}, false, 4100) == STOP && c.update(waveEvent(), false, 4200) == RIGHT;
}
static_assert(stopLocks(), "lock suppresses events and manual commands, resume drops old actions");

constexpr bool manualTest() {
    Controller c{};
    const uint32_t start = 0xfffffe00u;
    c.update(waveEvent(), false, start - 100);
    c.test(BACK, start);
    if (c.update(waveEvent(), true, start + 999) != BACK) return false;
    if (c.update(closeEvent(), false, start + 1000) != STOP) return false;
    if (c.update(waveEvent(), false, start + 1700) != STOP) return false;
    if (c.update(Events{}, false, start + 1900) != STOP) return false;
    c.test(FORWARD, start + 2000);
    c.lock();
    return c.update(Events{}, false, start + 2100) == STOP;
}
static_assert(manualTest(), "manual test handles timer rollover, cooldown and stop");

constexpr bool noStaleWarning() {
    Brain b{};
    b.update(waveEvent(), false, 0);
    b.update(closeEvent(), false, 100);
    Events clear{}; clear.closeEnd = true;
    b.update(clear, false, 200);
    b.update(Events{}, false, 1700);
    return b.update(Events{}, false, 2500) == STOP;
}
static_assert(noStaleWarning(), "a resolved warning does not play later");

constexpr bool rejectGlitch() {
    DistanceLogic::Monitor m{};
    Controller c{};
    for (uint32_t t = 0; t <= 200; t += 100) {
        const Events e = m.update(60, t == 100, t);
        if (c.update(e, m.touched, t) != STOP) return false;
    }
    return m.touches == 0;
}
static_assert(rejectGlitch(), "one noisy sample cannot start a wiggle");

// 太暗：慢慢左看右看，原地轉、轉回原方向
static_assert(turnBalance(LAMP) == 0 && inPlace(LAMP), "the lamp reminder turns in place and ends facing the user");
constexpr bool lamp() {
    Brain b{};
    if (b.update(Events{}, false, 0, true) != LEFT || b.action != LAMP) return false;
    for (uint32_t t = 100; t <= 2400; t += 100) b.update(Events{}, false, t);
    return b.action == NONE;
}
static_assert(lamp(), "dark starts the lamp reminder and it finishes");
// 遮手的事件只有一次（一個讀值），放開後扭一扭
constexpr bool coverPulse() {
    Brain b{};
    b.update(Events{}, true, 0);
    return b.update(Events{}, false, 100) == LEFT && b.action == HAPPY;
}
static_assert(coverPulse(), "a one-sample cover event starts the wiggle");
// 扭一扭時變暗，做完冷卻後補提醒
constexpr bool lampQueued() {
    Brain b{};
    b.update(Events{}, true, 0);
    b.update(Events{}, false, 100);
    b.update(Events{}, false, 200, true);
    for (uint32_t t = 300; t <= 2500; t += 100) b.update(Events{}, false, t);
    return b.action == LAMP;
}
static_assert(lampQueued(), "a dark reminder waits for the wiggle, then plays");
