/*
 * AIoT 期末實作：機器人啾啾的距離與光線感測
 * HC-SR04 量距離，光敏電阻量光線夠不夠、偵測手遮住，Serial Monitor 顯示讀值與事件
 *
 * 接線（見新版組裝手冊，馬達電源與板上 5V 分開，GND 共地）
 *   HC-SR04 VCC → 5V，GND → GND，Trig → D12
 *   HC-SR04 Echo → 2kΩ → D11，D11 再經 3kΩ 接 GND（5V 分壓成 3V）
 *   光敏電阻一腳 → 3V3，另一腳 → D10（A1），D10 再經 10kΩ 接 GND（越亮讀值越大）
 *   如果是三支腳的光敏模組：VCC → 3V3，GND → GND，AO → D10，並把 LIGHT_INVERT 改成 true
 *   輪子：兩顆 360 度連續旋轉伺服馬達，紅線 → 外接穩壓 5V，棕線 → 共地，橘線（訊號）左輪 → D1、右輪 → D2
 *   470µF 電容並在馬達電源正負端
 *   沒接伺服馬達也能照常量距離與光線
 *
 * 機器人動作（放在書桌上，只做原地左右轉，不會前進後退）
 *   手遮一下光敏電阻 → 原地扭一扭，揮手 → 轉身打招呼再轉回來，坐太近 → 左右搖提醒
 *   有人在座位但光線太暗超過 10 秒 → 慢慢左看右看提醒開燈，還是太暗每 60 秒再提醒一次
 *
 * Serial Monitor 設 115200
 *   每秒一行 DIST，事件發生時一行 EVENT，機器人開始動作時一行 MOVE
 *   輸入 r 切換原始讀值模式，每次量測都印出 RAW（距離與光線原始值），測試準確度與調整門檻時使用
 *   輸入 w 前進、s 後退、a 左轉、d 右轉各 1 秒，x 停止並鎖定，g 解除。只在輪子懸空時測試
 */
#include <AmebaServo.h>
#include "DistanceLogic.h"
#include "RobotMotion.h"
#include "LightLogic.h"

const int TRIG_PIN = 12;   // PE_4，與官方範例相同
const int ECHO_PIN = 11;   // PF_0，經分壓
const int LIGHT_PIN = A1;  // D10，PF_1，ADC 最高 3.3V
const bool LIGHT_INVERT = false;  // 越亮讀值越小時改成 true
const int WHEEL_L_PIN = 1; // PF_6，可輸出 PWM
const int WHEEL_R_PIN = 2; // PF_7，可輸出 PWM
// 分輪校正中立點和速度，先從低速開始
const int LEFT_STOP_US = 1500, RIGHT_STOP_US = 1500;
const int LEFT_SPEED_US = 120, RIGHT_SPEED_US = 120;
// 兩顆馬達裝在相反方向，前進時要反著轉。按 w 發現某一輪往後轉，就把那一輪的 1 改成 -1
const int LEFT_DIR = 1;
const int RIGHT_DIR = -1;
const uint32_t WHEEL_RELEASE_MS = 300;  // 停止 0.3 秒後不再送訊號，停止點不準時才不會慢慢轉
const uint32_t MEASURE_MS = 100;     // Datasheet 建議量測週期 60 毫秒以上
const uint32_t ECHO_TIMEOUT_US = 25000;  // 約 4.3 公尺，量不到就放棄，不讓程式卡 1 秒
const uint32_t REPORT_MS = 1000;

DistanceLogic::Median5 filter;
DistanceLogic::Monitor monitor;
LightLogic::Monitor light;
uint16_t lightRaw = 0, lightLevel = 0;
uint32_t lastMeasure = 0, lastReport = 0;
float rawCm = -1, smoothCm = -1;
bool rawMode = false;

AmebaServo wheelL, wheelR;
RobotMotion::Controller controller;
uint32_t stoppedAt = 0;
bool wheelsOn = false, stopping = false;

// 依動作設定兩個輪子，左轉是左輪後退、右輪前進
void driveWheels(RobotMotion::Move m, uint32_t now)
{
    int l = 0, r = 0;
    switch (m) {
    case RobotMotion::FORWARD: l = 1; r = 1; break;
    case RobotMotion::BACK: l = -1; r = -1; break;
    case RobotMotion::LEFT: l = -1; r = 1; break;
    case RobotMotion::RIGHT: l = 1; r = -1; break;
    default: break;
    }
    if (l == 0 && r == 0) {
        if (!wheelsOn) return;
        if (!stopping) {
            wheelL.writeMicroseconds(LEFT_STOP_US);
            wheelR.writeMicroseconds(RIGHT_STOP_US);
            stopping = true;
            stoppedAt = now;
        } else if (now - stoppedAt >= WHEEL_RELEASE_MS) {
            wheelL.detach();
            wheelR.detach();
            wheelsOn = false;
            stopping = false;
        }
        return;
    }
    stopping = false;
    if (!wheelsOn) {
        wheelL.attach(WHEEL_L_PIN);
        wheelR.attach(WHEEL_R_PIN);
        wheelsOn = true;
    }
    wheelL.writeMicroseconds(LEFT_STOP_US + LEFT_DIR * l * LEFT_SPEED_US);
    wheelR.writeMicroseconds(RIGHT_STOP_US + RIGHT_DIR * r * RIGHT_SPEED_US);
}

void printMove(const char *name, uint32_t now)
{
    Serial.print("MOVE,");
    Serial.print(now / 1000.0f, 1);
    Serial.print(',');
    Serial.println(name);
}

// 送 10 微秒觸發脈衝，量 Echo 高電位時間
float measureCm()
{
    digitalWrite(TRIG_PIN, LOW);
    delayMicroseconds(2);
    digitalWrite(TRIG_PIN, HIGH);
    delayMicroseconds(10);
    digitalWrite(TRIG_PIN, LOW);
    const uint32_t us = pulseIn(ECHO_PIN, HIGH, ECHO_TIMEOUT_US);
    return DistanceLogic::toCm(us);
}

void printEvent(const char *name, uint32_t now)
{
    Serial.print("EVENT,");
    Serial.print(now / 1000.0f, 1);
    Serial.print(',');
    Serial.println(name);
}

void setup()
{
    Serial.begin(115200);
    pinMode(TRIG_PIN, OUTPUT);
    digitalWrite(TRIG_PIN, LOW);
    pinMode(ECHO_PIN, INPUT);
    analogReadResolution(10);      // 光線讀值 0～1023
    pinMode(LED_BUILTIN, OUTPUT);  // 藍燈：坐太近
    pinMode(LED_G, OUTPUT);        // 綠燈：手遮住光敏電阻
    Serial.println("DIST,t_s,raw_cm,cm,valid,light,covered,too_close,present,dark,waves,taps");
}

void loop()
{
    const uint32_t now = millis();
    while (Serial.available()) {
        const char c = Serial.read();
        if (c == 'r') {
            rawMode = !rawMode;
            Serial.println(rawMode ? "# raw on" : "# raw off");
        } else if (c == 'x') {
            controller.lock();
            driveWheels(RobotMotion::STOP, now);
            printMove("STOP", now);
            Serial.println("# locked, g to resume");
        } else if (c == 'g') {
            controller.resume();
            Serial.println("# unlocked");
        } else if (c == 'w' || c == 's' || c == 'a' || c == 'd') {
            if (controller.locked) { Serial.println("# locked, g to resume"); continue; }
            // 手動測試輪子方向，各動 1 秒
            controller.test(c == 'w' ? RobotMotion::FORWARD : c == 's' ? RobotMotion::BACK : c == 'a' ? RobotMotion::LEFT : RobotMotion::RIGHT, now);
            driveWheels(controller.manual, now);
            printMove(c == 'w' ? "TEST_FORWARD" : c == 's' ? "TEST_BACK" : c == 'a' ? "TEST_LEFT" : "TEST_RIGHT", now);
        }
    }
    if (controller.expire(now) || stopping) driveWheels(RobotMotion::STOP, now);
    if (now - lastMeasure >= MEASURE_MS) {
        lastMeasure = now;
        rawCm = measureCm();
        filter.push(rawCm);
        smoothCm = filter.value();
        lightRaw = analogRead(LIGHT_PIN);
        lightLevel = LIGHT_INVERT ? 1023 - lightRaw : lightRaw;
        const DistanceLogic::Events e = monitor.update(smoothCm, false, now);
        const LightLogic::Events le = light.update(lightLevel, monitor.present, now);
        if (e.closeStart) printEvent("TOO_CLOSE", now);
        if (e.closeEnd) printEvent("CLOSE_CLEAR", now);
        if (e.wave) printEvent("WAVE", now);
        if (le.tap) printEvent("COVER", now);
        if (le.darkStart) printEvent("DARK", now);
        if (le.darkRemind) printEvent("STILL_DARK", now);
        if (le.darkEnd) printEvent("LIGHT_OK", now);
        if (e.leave) printEvent("LEAVE", now);
        if (e.back) printEvent("BACK", now);
        const RobotMotion::Move move = controller.update(e, le.tap, now, le.darkStart || le.darkRemind);
        if (controller.brain.started != RobotMotion::NONE) printMove(RobotMotion::actionName(controller.brain.started), now);
        driveWheels(move, now);
        digitalWrite(LED_BUILTIN, monitor.tooClose ? HIGH : LOW);
        digitalWrite(LED_G, light.covering ? HIGH : LOW);
        if (rawMode) {
            Serial.print("RAW,");
            Serial.print(now);
            Serial.print(',');
            Serial.print(rawCm, 1);
            Serial.print(',');
            Serial.println(lightRaw);
        }
    }
    if (now - lastReport >= REPORT_MS) {
        lastReport = now;
        Serial.print("DIST,");
        Serial.print(now / 1000.0f, 1);
        Serial.print(',');
        Serial.print(rawCm, 1);
        Serial.print(',');
        Serial.print(smoothCm, 1);
        Serial.print(',');
        Serial.print(DistanceLogic::valid(smoothCm) ? 1 : 0);
        Serial.print(',');
        Serial.print(lightLevel);
        Serial.print(',');
        Serial.print(light.covering ? 1 : 0);
        Serial.print(',');
        Serial.print(monitor.tooClose ? 1 : 0);
        Serial.print(',');
        Serial.print(monitor.present ? 1 : 0);
        Serial.print(',');
        Serial.print(light.dark ? 1 : 0);
        Serial.print(',');
        Serial.print(monitor.waves);
        Serial.print(',');
        Serial.println(light.taps);
    }
}
