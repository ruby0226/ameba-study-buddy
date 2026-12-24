#pragma once
#include <stdint.h>
#include "DistanceLogic.h"

// 機器人啾啾的動作規則：放在書桌上，只做原地左右轉，依遮手、光線與距離事件決定兩個輪子怎麼轉，不碰硬體，電腦上就能測
#if __cplusplus >= 201402L
#define MOTION_FN constexpr
#else
#define MOTION_FN inline
#endif

namespace RobotMotion {
enum Move : uint8_t { STOP, FORWARD, BACK, LEFT, RIGHT };  // FORWARD、BACK 只給手動測試輪子方向用
enum Action : uint8_t { NONE, HAPPY, HELLO, WARN, LAMP };

// 動作做完 0.8 秒內不接新事件，避免自己轉動時量到的距離變化又被當成揮手
constexpr uint32_t COOLDOWN_MS = 800;

struct Step { Move move; uint16_t ms; };

// 兩邊命令時間相同，實際角度仍會受摩擦、左右輪差異影響。ms 為 0 代表結束。
MOTION_FN Step stepOf(Action a, uint8_t i)
{
    switch (a) {
    case HAPPY: {  // 手遮一下：左右扭兩下
        const Step s[] = {{LEFT, 200}, {RIGHT, 400}, {LEFT, 400}, {RIGHT, 200}};
        return i < 4 ? s[i] : Step{STOP, 0};
    }
    case HELLO: {  // 揮手：轉身再轉回來
        const Step s[] = {{RIGHT, 700}, {STOP, 300}, {LEFT, 700}};
        return i < 3 ? s[i] : Step{STOP, 0};
    }
    case WARN: {  // 坐太近：快速左右搖
        const Step s[] = {{LEFT, 100}, {RIGHT, 200}, {LEFT, 200}, {RIGHT, 200}, {LEFT, 100}};
        return i < 5 ? s[i] : Step{STOP, 0};
    }
    case LAMP: {  // 太暗：慢慢左看右看，像在找燈
        const Step s[] = {{LEFT, 400}, {STOP, 400}, {RIGHT, 800}, {STOP, 400}, {LEFT, 400}};
        return i < 5 ? s[i] : Step{STOP, 0};
    }
    default:
        return Step{STOP, 0};
    }
}

struct Brain {
    Action action = NONE;
    uint8_t step = 0;
    uint32_t stepStart = 0, doneAt = 0;
    bool pressing = false, cooling = false, pendingWarn = false, pendingLamp = false;
    Action started = NONE;  // 這次 update 開始的動作，給 Serial 印出

    MOTION_FN void begin(Action a, uint32_t now) { action = a; step = 0; stepStart = now; started = a; }

    // 照目前動作的步驟走，走完就停下並開始冷卻
    MOTION_FN Move play(uint32_t now)
    {
        Step s = stepOf(action, step);
        while (s.ms && now - stepStart >= s.ms) { stepStart += s.ms; ++step; s = stepOf(action, step); }
        if (!s.ms) { action = NONE; cooling = true; doneAt = now; return STOP; }
        return s.move;
    }

    // 每量一次距離就呼叫，回傳接下來兩個輪子要怎麼轉
    // touched：手遮住光敏電阻，放開時扭一扭。dark：光線太暗要提醒
    MOTION_FN Move update(const DistanceLogic::Events &e, bool touched, uint32_t now, bool dark = false)
    {
        started = NONE;
        bool tap = false;
        if (touched) pressing = true;
        else if (pressing) { pressing = false; tap = true; }  // 遮完放開才扭
        if (e.closeStart) pendingWarn = true;
        if (e.closeEnd || e.leave) pendingWarn = false;
        if (dark) pendingLamp = true;
        if (e.leave) pendingLamp = false;

        // 動作做到一半不接新事件，做完冷卻一下再接
        if (action != NONE) return play(now);
        if (cooling && now - doneAt < COOLDOWN_MS) return STOP;
        cooling = false;
        if (tap) begin(HAPPY, now);
        else if (pendingWarn) { pendingWarn = false; begin(WARN, now); }
        else if (pendingLamp) { pendingLamp = false; begin(LAMP, now); }
        else if (e.wave) begin(HELLO, now);
        else return STOP;
        return play(now);
    }
};

// x 鎖定至 g 或重新開機。測輪期間丟棄自動動作，避免試車後接續舊動作。
struct Controller {
    Brain brain{};
    Move manual = STOP;
    bool locked = false;
    uint32_t since = 0;
    static constexpr uint32_t TEST_MS = 1000;

    MOTION_FN void lock() {
        locked = true;
        manual = STOP;
        brain = Brain{};
    }
    MOTION_FN void resume() { locked = false; }
    MOTION_FN void test(Move m, uint32_t now) {
        if (locked) return;
        brain = Brain{};
        manual = m;
        since = now;
    }
    MOTION_FN bool expire(uint32_t now) {
        if (manual == STOP || now - since < TEST_MS) return false;
        manual = STOP;
        brain.cooling = true;
        brain.doneAt = now;
        return true;
    }
    MOTION_FN Move update(const DistanceLogic::Events &e, bool touched, uint32_t now, bool dark = false) {
        if (locked) return STOP;
        if (expire(now)) return STOP;
        if (manual != STOP) return manual;
        return brain.update(e, touched, now, dark);
    }
};

inline const char *actionName(Action a)
{
    switch (a) {
    case HAPPY: return "HAPPY";
    case HELLO: return "HELLO";
    case WARN: return "WARN";
    case LAMP: return "LAMP";
    default: return "NONE";
    }
}
}
#undef MOTION_FN
