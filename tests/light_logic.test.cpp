#include "../Final_HCSR04_Touch/LightLogic.h"
using namespace LightLogic;

// 編譯時直接檢查，失敗就不會通過
// 每 100 毫秒餵一次固定亮度
constexpr Monitor run(Monitor m, uint16_t level, uint32_t from, uint32_t to, bool present = true) {
    for (uint32_t t = from; t <= to; t += 100) m.update(level, present, t);
    return m;
}
constexpr Monitor lit() { return run(Monitor{}, 600, 0, 2000); }

// 手遮 0.5 秒再放開，算一次
static_assert(run(run(lit(), 100, 2100, 2600), 600, 2700, 3000).taps == 1, "a short cover counts as a tap");
// 只遮 0.1 秒是雜訊，不算
static_assert(run(run(lit(), 100, 2100, 2100), 600, 2200, 3000).taps == 0, "a flicker is not a tap");
// 遮超過 2 秒當成燈被關掉，亮回來也不算遮手
static_assert(run(run(lit(), 100, 2100, 5000), 600, 5100, 6000).taps == 0, "a long dark spell is not a tap");
// 只暗一點點（人靠近擋到一點光）不算遮手
static_assert(run(run(lit(), 400, 2100, 2600), 600, 2700, 3000).taps == 0, "a small shadow is not a tap");
// 遮兩次算兩次
static_assert(run(run(run(run(lit(), 100, 2100, 2500), 600, 2600, 3500), 100, 3600, 4000), 600, 4100, 4500).taps == 2, "two covers count twice");

// 太暗：有人在座位，暗 10 秒才提醒
static_assert(!run(lit(), 100, 2100, 11000).dark, "not dark before 10 seconds");
static_assert(run(lit(), 100, 2100, 12200).dark, "dark after 10 seconds with someone seated");
// 沒人在座位不提醒
static_assert(!run(lit(), 100, 2100, 30000, false).dark, "no reminder when nobody is there");
// 解除要亮到 OK 以上，在 DARK 和 OK 之間不會一直切換
static_assert(run(run(lit(), 100, 2100, 12200), 230, 12300, 13000).dark, "between the two levels it stays dark");
static_assert(!run(run(lit(), 100, 2100, 12200), 300, 12300, 13000).dark, "bright enough clears it");

// 事件：開始提醒一次，一直暗每 60 秒再提醒，亮了發出解除
constexpr int count(int which) {
    Monitor m = lit();
    int n = 0;
    for (uint32_t t = 2100; t <= 140000; t += 100) {
        const Events e = m.update(t < 130000 ? 100 : 600, true, t);
        n += which == 0 ? e.darkStart : which == 1 ? e.darkRemind : which == 2 ? e.darkEnd : e.tap;
    }
    return n;
}
static_assert(count(0) == 1 && count(1) == 1 && count(2) == 1 && count(3) == 0,
              "one start, one 60-second reminder, one clear, and the lights going off is not a tap");
