# 機器人啾啾：HC-SR04 距離與光敏電阻

物聯網概論與應用期末實作。AMB82-MINI 用 HC-SR04 量使用者和桌子的距離，用光敏電阻量光線，判斷坐太近、在座、揮手、手遮住感測器與光線太暗，結果輸出到 Serial Monitor，板上 LED 也會亮。

**本版使用 D10（A1）讀取類比光線值，請依下方接線表組裝。** 互動版使用 D16，兩版的光敏接線與馬達啟動方式不同。插拔線材前先拔掉馬達電源與 USB。

## 材料

| 材料 | 數量 |
| --- | --- |
| AMB82-MINI 開發板 | 1 |
| HC-SR04 超音波測距模組 | 1 |
| 光敏電阻（GL5528）或三支腳的光敏模組 | 1 |
| 10kΩ 電阻（只有單顆光敏電阻才需要） | 1 |
| 1kΩ、1%、1/4W 插腳電阻 | 5 顆（組成 2kΩ 與 3kΩ） |
| 400 孔麵包板、20cm 杜邦線（公對公、公對母） | 1 塊、各 20 條 |
| 360 度連續旋轉伺服馬達（SG90 360° 或 MG90S 360°） | 2 |
| 470µF 16V 電解電容 | 1 |
| 外接穩壓 5V 電源、相配的免焊接頭與伺服分接線 | 各 1 組，電流容量依兩輪堵轉電流總和留餘量 |
| USB 資料線、電腦或行動電源 | 各 1 |
| 小紙盒、瓶蓋、橡皮筋、厚紙板、束帶、雙面膠 | 1 盒、3 蓋、4 條橡皮筋，其餘按需 |

## 接線

| 模組腳位 | 接到 |
| --- | --- |
| HC-SR04 VCC | 板上 5V |
| HC-SR04 Trig | D12（PE_4） |
| HC-SR04 Echo | 經兩顆 1kΩ 串聯到 D11（PF_0），D11 再經三顆 1kΩ 串聯接 GND |
| HC-SR04 GND | GND |
| 光敏電阻一腳 | 3V3（不要接 5V，D10 最高只能 3.3V） |
| 光敏電阻另一腳 | D10（A1，PF_1），D10 再經 10kΩ 接 GND |
| 光敏模組（如果用模組） | VCC → 3V3，GND → GND，AO → D10，程式的 `LIGHT_INVERT` 改成 `true` |
| 伺服馬達紅線、棕線 | 外接穩壓 5V、外接 GND，外接 GND 與板子 GND 相連 |
| 左輪伺服馬達訊號（橘線） | D1（PF_6，PWM） |
| 右輪伺服馬達訊號（橘線） | D2（PF_7，PWM） |
| 470µF 電容 | 靠近馬達分接處，正極接外接 5V，標有負號的腳接外接 GND |

沒接伺服馬達時，程式照常量距離與光線，輪子的訊號只是沒有接收端。


HC-SR04 的 Echo 輸出 5V，不能直連 D11。舊版 1kΩ / 2kΩ 在 5V 時約 3.33V，新版改為 5V × 3 ÷ (2 + 3) = 3.0V，讓電壓容差多留一點空間。兩組電源只共地，外接 +5V 不接板上 5V 或 3V3。馬達電流走額定足夠的分接線，避開板子和麵包板。

參考 [Arduino 伺服供電](https://docs.arduino.cc/learn/electronics/servo-motors/)、[Adafruit 共地接法](https://learn.adafruit.com/using-servos-with-circuitpython/hardware) 與 [HC-SR04 腳位](https://learn.adafruit.com/ultrasonic-sonar-distance-sensors/pinouts)。

## 燒錄

1. Arduino IDE 安裝 AmebaPro2 套件 4.1.1，開發板選 AMB82-MINI。
2. 開啟 `Final_HCSR04_Touch.ino`，同資料夾的 `DistanceLogic.h`、`LightLogic.h`、`RobotMotion.h` 會一起編譯，不需要額外函式庫。
3. 上傳。無法自動進入燒錄模式時，按住 BOOT、按一下 RST、放開 BOOT 再上傳。上傳完按一下 RST。

## 輸出

Serial Monitor 設 115200。

```text
DIST,t_s,raw_cm,cm,valid,light,covered,too_close,present,dark,waves,taps
EVENT,t_s,TOO_CLOSE
```

- `DIST` 每秒一行：原始讀值、中位數濾波後的距離、是否有效、光線（0～1023，越大越亮）、是否正被手遮住、是否坐太近、是否在座、是否太暗、揮手與遮手累計次數。
- `EVENT` 事件發生時一行：`TOO_CLOSE`、`CLOSE_CLEAR`、`WAVE`、`COVER`、`DARK`、`STILL_DARK`、`LIGHT_OK`、`LEAVE`、`BACK`。
- 輸入 `r` 切換原始讀值模式，每 100 毫秒印一行 `RAW,毫秒,公分,光線原始值`。

板上藍燈亮代表坐太近，綠燈亮代表手正遮住光敏電阻。

機器人開始動作時印一行 `MOVE,t_s,NAME`：`HAPPY`、`HELLO`、`WARN`、`LAMP`，手動測試時是 `TEST_FORWARD` 這類名稱。

| 輸入 | 作用 |
| --- | --- |
| `w`、`s`、`a`、`d` | 前進、後退、左轉、右轉 1 秒，只在輪子懸空時用來確認輪子方向 |
| `x` | 取消目前動作，鎖住自動和手動動作，感測與報表照常 |
| `g` | 解除鎖定。重新開機也會解除，舊動作不補做 |

按 `w` 時如果某一輪往後轉，把程式開頭那一輪的 `LEFT_DIR` 或 `RIGHT_DIR` 從 `1` 改成 `-1`（或反過來）。

開機預設可動。先架空輪子，確認無人碰輪再送電。每個測試指令以 1 秒為限，重送會重新計時。左右輪中立點分別用 `LEFT_STOP_US` 和 `RIGHT_STOP_US`，預設 1500。若停車時短暫爬行，可每次微調 5 µs 後重測。左右速度偏移量各從 120 µs 起，偏快的一輪每次減 10 µs 再測。`x` 是軟體停止，無法替代切斷馬達電源。

## 機器人動作

| 情況 | 動作 |
| --- | --- |
| 手遮一下光敏電阻 | 原地左右扭兩下 |
| 揮手 | 右轉 0.7 秒、停 0.3 秒、再左轉回來 |
| 坐太近 | 快速左右搖，提醒退後 |
| 有人在座位、光線太暗 | 慢慢左看右看，提醒開燈，還是太暗每 60 秒再提醒一次 |

自動動作只下達等時左右旋轉指令。輪徑、摩擦和馬達轉速差都會讓車身偏移，沒有防墜感測，先在地面測試，桌上使用須有實體擋邊。動作完成後冷卻 0.8 秒，期間忽略揮手。尚未執行的靠近提醒在距離恢復或人離開時取消，開燈提醒在人離開時取消。規則在 `RobotMotion.h`，`tests/robot_motion.test.cpp` 有 20 項編譯時測試，`tests/light_logic.test.cpp` 有 11 項。

## 判斷規則

| 功能 | 規則 |
| --- | --- |
| 坐太近 | 小於 25 公分持續 5 秒提醒，退到 30 公分以上解除 |
| 在座 | 120 公分內有人算在座，超過 10 秒都沒有才算離開 |
| 揮手 | 從 40 公分外，1 秒內靠近到 10 公分內，1.5 秒內再離開到 20 公分外 |
| 手遮住 | 突然暗到平常亮度一半以下，0.2～2 秒內亮回來才算。遮超過 2 秒當成關燈 |
| 太暗 | 有人在座位，讀值低於 200 持續 10 秒提醒，亮到 260 以上解除。門檻要接上後在實際書桌燈下量了再調 |

每 100 毫秒量一次，`pulseIn` 設 25 毫秒逾時（SDK 預設 1 秒，量不到時會卡住程式），取最近 5 次的中位數。

## 測試

規則測試不需要板子，用 ARM 編譯器編譯就會檢查：

```text
arm-none-eabi-g++ -std=c++14 -fsyntax-only tests/distance_logic.test.cpp
arm-none-eabi-g++ -std=c++14 -fsyntax-only tests/robot_motion.test.cpp
arm-none-eabi-g++ -std=c++14 -fsyntax-only tests/light_logic.test.cpp
```

實機測試用 `scripts/record-distance.ps1`，板子插上、關掉 Serial Monitor 後執行，每次擺好按 Enter，自動記錄到 `期末_測試紀錄.csv`：

```text
powershell -ExecutionPolicy Bypass -File scripts\record-distance.ps1 -Port COM3 -Condition 距離 -Actual 30 -Target 書本 -Angle 0
powershell -ExecutionPolicy Bypass -File scripts\record-distance.ps1 -Port COM3 -Condition 坐太近 -Event TOO_CLOSE -Seconds 10
```
