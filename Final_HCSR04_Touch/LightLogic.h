#pragma once
#include <stdint.h>

// 光敏電阻的判斷規則：光線夠不夠、手有沒有遮住感測器。不碰硬體，電腦上就能測
// 讀值 0～1023，數字越大越亮（主程式負責把方向轉成越亮越大）
#if __cplusplus >= 201402L
#define LIGHT_FN constexpr
#else
#define LIGHT_FN inline
#endif

namespace LightLogic {
// 太暗：低於 DARK 持續 10 秒才提醒，亮到 OK 以上才解除。實際數字要接上後在書桌燈下量了再改
constexpr uint16_t DARK = 200, OK = 260;
constexpr uint32_t DARK_MS = 10000;
// 一直太暗，每 60 秒再提醒一次
constexpr uint32_t REMIND_MS = 60000;
// 遮手：突然掉到平常亮度的一半以下，0.2～2 秒內放開才算。遮超過 2 秒當成燈被關掉，不算遮手
constexpr uint32_t COVER_MIN_MS = 200, COVER_MAX_MS = 2000;
// 平常亮度要至少這麼亮才判斷遮手，太暗時遮不遮差別不大
constexpr uint16_t COVER_BASE_MIN = 150;

struct Events { bool tap = false, darkStart = false, darkRemind = false, darkEnd = false; };

struct Monitor {
    uint16_t base = 0;  // 平常亮度，遮手時不更新
    bool started = false, covering = false, dark = false, darkCounting = false;
    uint32_t coverSince = 0, darkSince = 0, lastRemind = 0;
    uint32_t taps = 0;

    // 每 100 毫秒呼叫一次，present 是 HC-SR04 判斷有沒有人坐在桌前
    LIGHT_FN Events update(uint16_t level, bool present, uint32_t now) {
        Events e{};
        if (!started) { started = true; base = level; }

        // 遮手
        if (!covering && base >= COVER_BASE_MIN && level * 2 < base) { covering = true; coverSince = now; }
        if (covering) {
            const uint32_t held = now - coverSince;
            if (level * 4 >= base * 3) {  // 回到平常亮度的四分之三以上就算放開
                covering = false;
                if (held >= COVER_MIN_MS && held <= COVER_MAX_MS) { e.tap = true; ++taps; }
            } else if (held > COVER_MAX_MS) {
                covering = false;  // 遮太久，當成環境變暗，平常亮度改成現在的亮度
                base = level;
                if (level < DARK) { darkCounting = true; darkSince = coverSince; }  // 太暗從真正變暗那一刻算起
            }
        }
        if (!covering) base = static_cast<uint16_t>((base * 7u + level) / 8u);  // 慢慢跟上環境亮度

        // 太暗，遮手中不算
        if (covering) return e;
        const bool low = dark ? level < OK : level < DARK;
        if (!dark) {
            if (low && present) {
                if (!darkCounting) { darkCounting = true; darkSince = now; }
                if (now - darkSince >= DARK_MS) { dark = true; e.darkStart = true; lastRemind = now; }
            } else darkCounting = false;
        } else if (!low) {
            dark = false; darkCounting = false; e.darkEnd = true;
        } else if (present && now - lastRemind >= REMIND_MS) {
            lastRemind = now; e.darkRemind = true;
        }
        return e;
    }
};
}
#undef LIGHT_FN
