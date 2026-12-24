#pragma once
#include <stdint.h>

// HC-SR04 與 TTP223 的判斷規則，不碰硬體，電腦上就能測
#if __cplusplus >= 201402L
#define DIST_FN constexpr
#else
#define DIST_FN inline
#endif

namespace DistanceLogic {
// Datasheet 量測範圍 2～400 公分，超出就當量不到
constexpr float MIN_CM = 2, MAX_CM = 400;
// 坐太近：小於 25 公分持續 2 秒就提醒，退到 30 公分以上才解除，避免在邊界一直閃
constexpr float CLOSE_CM = 25, CLOSE_CLEAR_CM = 30;
constexpr uint32_t CLOSE_MS = 2000;
// 在座：120 公分內有人，超過 10 秒都沒有才算離開
constexpr float SEAT_CM = 120;
constexpr uint32_t AWAY_MS = 10000;
// 揮手：從 40 公分以外，1 秒內靠近到 10 公分以內，再在 1.5 秒內離開到 20 公分以外
constexpr float WAVE_FAR_CM = 40, WAVE_NEAR_CM = 10, WAVE_LEAVE_CM = 20;
constexpr uint32_t WAVE_IN_MS = 1000, WAVE_OUT_MS = 1500;
// 觸摸要穩定 50 毫秒才算，濾掉雜訊
constexpr uint32_t TOUCH_MS = 50;

// Echo 高電位時間（微秒）換成公分，0 代表沒收到回波
DIST_FN float toCm(uint32_t echoUs) { return echoUs == 0 ? -1.0f : echoUs / 58.0f; }
DIST_FN bool valid(float cm) { return cm >= MIN_CM && cm <= MAX_CM; }

// 最近 5 次讀值取中位數，偶發跳值不影響。有效讀值不到 3 次就回報量不到
struct Median5 {
    float v[5]{};
    int count = 0, next = 0;
    DIST_FN void push(float cm) {
        v[next] = cm;
        next = (next + 1) % 5;
        if (count < 5) ++count;
    }
    DIST_FN float value() const {
        float s[5]{};
        int n = 0;
        for (int i = 0; i < count; ++i) if (valid(v[i])) s[n++] = v[i];
        if (n < 3) return -1.0f;
        for (int i = 1; i < n; ++i)
            for (int j = i; j > 0 && s[j - 1] > s[j]; --j) { const float t = s[j]; s[j] = s[j - 1]; s[j - 1] = t; }
        return s[n / 2];
    }
};

struct Events { bool closeStart = false, closeEnd = false, wave = false, touch = false, leave = false, back = false; };

// 每量一次距離、讀一次觸摸就呼叫 update，回傳這次發生的事件
struct Monitor {
    bool tooClose = false, present = false, touched = false;
    uint32_t closeSince = 0, lastSeat = 0, farAt = 0, nearAt = 0, touchSince = 0;
    bool closing = false, hasFar = false, armed = false, touchHigh = false, started = false;
    uint32_t waves = 0, touches = 0;

    DIST_FN Events update(float cm, bool touchPin, uint32_t now) {
        Events e{};
        const bool ok = valid(cm);
        if (!started) { started = true; lastSeat = now; }
        // 坐太近
        if (ok && cm < CLOSE_CM) {
            if (!closing) { closing = true; closeSince = now; }
            if (!tooClose && now - closeSince >= CLOSE_MS) { tooClose = true; e.closeStart = true; }
        } else {
            closing = false;
            if (tooClose && ok && cm >= CLOSE_CLEAR_CM) { tooClose = false; e.closeEnd = true; }
        }
        // 在座與離開
        if (ok && cm <= SEAT_CM) {
            lastSeat = now;
            if (!present) { present = true; e.back = true; }
        } else if (present && now - lastSeat > AWAY_MS) {
            present = false; e.leave = true;
        }
        // 揮手
        if (ok && cm >= WAVE_FAR_CM) { hasFar = true; farAt = now; }
        if (ok && cm <= WAVE_NEAR_CM && hasFar && now - farAt <= WAVE_IN_MS && !armed) { armed = true; nearAt = now; }
        if (armed) {
            if (ok && cm >= WAVE_LEAVE_CM) { armed = false; hasFar = false; e.wave = true; ++waves; }
            else if (now - nearAt > WAVE_OUT_MS) armed = false;
        }
        // 觸摸
        if (touchPin) {
            if (!touchHigh) { touchHigh = true; touchSince = now; }
            if (!touched && now - touchSince >= TOUCH_MS) { touched = true; e.touch = true; ++touches; }
        } else { touchHigh = false; touched = false; }
        return e;
    }
};
}
#undef DIST_FN
