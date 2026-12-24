#include "../Final_HCSR04_Touch/DistanceLogic.h"
using namespace DistanceLogic;

// 編譯時直接檢查，失敗就不會通過

// 換算：58 微秒約 1 公分，沒收到回波是無效
static_assert(toCm(1740) > 29.9f && toCm(1740) < 30.1f, "1740 us is 30 cm");
static_assert(!valid(toCm(0)) && !valid(1.0f) && !valid(450.0f) && valid(2.0f) && valid(400.0f), "range 2 to 400 cm");

// 中位數：一次跳值不影響，有效值不到 3 個就回報量不到
constexpr float medianOf(float a, float b, float c, float d, float e) {
    Median5 m{}; m.push(a); m.push(b); m.push(c); m.push(d); m.push(e); return m.value();
}
static_assert(medianOf(30, 31, 300, 29, 30) == 30, "one spike is ignored");
static_assert(medianOf(30, -1, 31, -1, 29) == 30, "lost echoes are skipped");
static_assert(medianOf(30, -1, -1, -1, 29) < 0, "too few valid readings means no distance");
constexpr float lastFive() {
    Median5 m{}; for (int i = 0; i < 5; ++i) m.push(80); for (int i = 0; i < 5; ++i) m.push(20); return m.value();
}
static_assert(lastFive() == 20, "only the latest five readings count");

// 用固定距離跑 Monitor，每 100 毫秒一次
constexpr Monitor run(Monitor m, float cm, uint32_t from, uint32_t to, bool touch = false) {
    for (uint32_t t = from; t <= to; t += 100) m.update(cm, touch, t);
    return m;
}

// 坐太近：未滿 5 秒不提醒，滿 5 秒提醒，退到 30 公分以上才解除
static_assert(!run(Monitor{}, 20, 0, 4800).tooClose, "under 5 s is not too close");
static_assert(run(Monitor{}, 20, 0, 5100).tooClose, "5 s under 25 cm is too close");
static_assert(run(run(Monitor{}, 20, 0, 5100), 27, 5200, 8000).tooClose, "27 cm is not far enough to clear");
static_assert(!run(run(Monitor{}, 20, 0, 5100), 40, 5200, 5400).tooClose, "back to 40 cm clears the alert");
static_assert(!run(run(run(Monitor{}, 20, 0, 3000), 50, 3100, 3200), 20, 3300, 7000).tooClose, "leaning back restarts the 5 s count");

// 在座：120 公分內算在座，量不到超過 10 秒才算離開
static_assert(run(Monitor{}, 60, 0, 1000).present, "60 cm is seated");
static_assert(run(run(Monitor{}, 60, 0, 1000), -1, 1100, 10900).present, "short loss keeps the seat");
static_assert(!run(run(Monitor{}, 60, 0, 1000), -1, 1100, 11200).present, "over 10 s with nobody means away");
static_assert(!run(run(Monitor{}, 60, 0, 1000), 250, 1100, 11200).present, "far wall is not a person");

// 揮手：40 公分外 → 1 秒內到 10 公分內 → 離開到 20 公分外，算一次
constexpr uint32_t waveCount(float far, float near, uint32_t nearMs, float after) {
    Monitor m = run(Monitor{}, far, 0, 1000);
    m = run(m, near, 1100, 1100 + nearMs);
    m = run(m, after, 1200 + nearMs, 1600 + nearMs);
    return m.waves;
}
static_assert(waveCount(60, 8, 300, 60) == 1, "quick hand in and out is one wave");
static_assert(waveCount(30, 8, 300, 60) == 0, "starting closer than 40 cm is not a wave");
static_assert(waveCount(60, 8, 2000, 60) == 0, "staying near too long is not a wave");
static_assert(waveCount(60, 15, 300, 60) == 0, "not close enough is not a wave");

// 觸摸：穩定 50 毫秒才算，按住只算一次，放開再摸算第二次
static_assert(run(Monitor{}, 60, 0, 300, true).touches == 1, "holding counts once");
static_assert(run(run(run(Monitor{}, 60, 0, 300, true), 60, 400, 600), 60, 700, 900, true).touches == 2, "release and touch again counts twice");
static_assert(!run(Monitor{}, 60, 0, 300).touched, "no touch, no event");
