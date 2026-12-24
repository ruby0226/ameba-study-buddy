// 啾啾互動版，配合「啾啾_互動版_接線與手作設計圖.pdf」。上電鎖輪，鏡頭及點頭伺服預設關閉。
#include <AmebaServo.h>
#include "RobotMotion.h"
#include "HeadCamera.h"

const int TRIG = 12, ECHO = 11, LIGHT_DO = 16;
const int LEFT_DIR = 1, RIGHT_DIR = -1;
const int LEFT_STOP_US = 1500, RIGHT_STOP_US = 1500;
const int LEFT_SPEED_US = 120, RIGHT_SPEED_US = 120;
AmebaServo leftWheel, rightWheel;
DistanceLogic::Median5 filter;
DistanceLogic::Monitor monitor;
RobotMotion::Brain brain;
char mode = 'x';
const int HEAD_DELTA=120; // 若點頭變仰頭，改為 -120
AmebaServo headServo;
Study::Lamp lamp;
Study::Focus focus;
bool headEnabled=false, headAttached=false, nodding=false, flashing=false;
uint32_t trialAt=0, sampled=0, reported=0, headAt=0, flashAt=0;
bool moving=false;
bool cameraOnly=false;
uint32_t movedAt=0;

// 空轉時先送中立脈波 300 ms 再解除 PWM，不接收馬達電源回饋。
void wheels(int left, int right, uint32_t now) {
    static bool attached = false, braking = false;
    static uint32_t since = 0;
    if (!left && !right) {
        if (!attached) return;
        if (!braking) {
            leftWheel.writeMicroseconds(LEFT_STOP_US);
            rightWheel.writeMicroseconds(RIGHT_STOP_US);
            braking = true;
            since = now;
        } else if (now - since >= 300) {
            leftWheel.detach();
            rightWheel.detach();
            attached = braking = false;
        }
        return;
    }
    if (!attached) {
        leftWheel.attach(1);
        rightWheel.attach(2);
        attached = true;
    }
    braking = false;
    leftWheel.writeMicroseconds(LEFT_STOP_US + LEFT_DIR * left * LEFT_SPEED_US);
    rightWheel.writeMicroseconds(RIGHT_STOP_US + RIGHT_DIR * right * RIGHT_SPEED_US);
}

void headMove(bool nod, uint32_t now) {
    if (!headAttached) headServo.attach(3);
    headEnabled=headAttached=true;
    nodding=nod;
    headAt=now;
    headServo.writeMicroseconds(1500+(nod ? HEAD_DELTA : 0));
    Serial.println(nod ? "NOD" : "CENTER");
}
void serviceHead(uint32_t now) {
    if (!headAttached) return;
    if (nodding && now-headAt>=250) {
        headServo.writeMicroseconds(1500);
        nodding=false;
    }
    if (now-headAt>=650) {
        headServo.detach();
        headAttached=false;
    }
}
void stopMotion(uint32_t now) {
    wheels(0,0,now);
    if (headAttached) headServo.detach();
    headAttached=nodding=false;
    brain=RobotMotion::Brain{};
}
void setMode(char next, uint32_t now) {
    stopMotion(now);
    mode=next;
    trialAt=now;
    if (mode=='x') headEnabled=false;
    if (mode=='l') wheels(1,0,now);
    if (mode=='r') wheels(0,1,now);
    Serial.println(mode=='x' ? "LOCK" : mode=='l' ? "LEFT TEST" : mode=='r' ? "RIGHT TEST" : "AUTO");
}
void answerUser(Study::Answer a,uint32_t now,bool canMove) {
    if (a==Study::SILENT) return;
    focus.answer(a,now);
    Serial.println(a==Study::YES ? "YES | FOCUS" : "NO | PAUSED");
    flashAt=now;
    flashing=true;
    if (!canMove || mode!='g') return;
    if (a==Study::YES && headEnabled) headMove(true,now);
    if (a==Study::NO) {
        brain.begin(RobotMotion::WARN,now);
        Serial.println("SHAKE");
    }
}
void setup() {
    Serial.begin(115200);
    pinMode(TRIG,OUTPUT);
    digitalWrite(TRIG,LOW);
    pinMode(ECHO,INPUT);
    pinMode(LIGHT_DO,INPUT_PULLUP); // 光敏板未接時預設暗，禁止自動轉輪
    pinMode(LED_G,OUTPUT);
    pinMode(LED_BUILTIN,OUTPUT);
    Serial.println("LOCK | l/r wheels | h center | n nod | g auto | x lock");
    Serial.println("c camera/calibrate | v camera off | y focus | p pause");
    Serial.println("k camera only, no sensors or motors until RESET");
}
void loop() {
    const uint32_t now=millis();
    if (focus.tick(now)) {
        Serial.println("FOCUS DONE | BREAK");
        flashing=true; flashAt=now;
    }
    serviceHead(now);
    if ((mode=='l' || mode=='r') && now-trialAt>=500) setMode('x',now);
    if (mode=='x' || (mode=='g' && brain.action==RobotMotion::NONE)) wheels(0,0,now);
    DistanceLogic::Events e{};
    Study::LampEvent event=Study::QUIET;
    if (!cameraOnly && now-sampled>=100) {
        sampled=now;
        digitalWrite(TRIG,HIGH);
        delayMicroseconds(10);
        digitalWrite(TRIG,LOW);
        filter.push(DistanceLogic::toCm(pulseIn(ECHO,HIGH,25000UL)));
        e=monitor.update(filter.value(),false,now);
        event=lamp.update(digitalRead(LIGHT_DO)==HIGH,monitor.present,now);
        if (event==Study::TOO_DIM) Serial.println("TOO DIM | turn on desk lamp");
        if (event==Study::REST) Serial.println("SLEEP");
        if (event==Study::WAKE) Serial.println("WAKE");
        if (event==Study::RESTORED) Serial.println("LIGHT OK");
        if (event==Study::TAP) Serial.println("TAP");
    }
    const bool lit=sampled && !lamp.pending && !lamp.dark && !lamp.checking;
    if (mode=='g' && !lit) stopMotion(now);
    if (headAttached || mode=='l' || mode=='r' || brain.action!=RobotMotion::NONE) {
        moving=true; movedAt=now;
    } else if (now-movedAt>=800) moving=false;

    Study::Answer a=Study::SILENT;
    while (Serial.available()) {
        const char cmd=Serial.read();
        if (cmd=='x') {
            setMode('x',now);
            while (Serial.available()) Serial.read();
            return;
        }
        if (cmd=='y') a=Study::YES;
        if (cmd=='p') a=Study::NO;
        if (mode!='x' || headAttached) continue;
        if (cmd=='k') {
            cameraOnly=true;
            headEnabled=false;
            lamp=Study::Lamp{};
            monitor=DistanceLogic::Monitor{};
            filter=DistanceLogic::Median5{};
            Serial.println("CAM ONLY | sensors and motors disabled until RESET");
            HeadCamera::start();
            return;
        }
        if (cmd=='c' || cmd=='v') {
            if (cmd=='c') HeadCamera::start();
            else HeadCamera::stop();
            return;
        }
        if (cameraOnly) continue;
        if (cmd=='h') headMove(false,now);
        if (cmd=='n' && headEnabled) headMove(true,now);
        if (cmd=='l' || cmd=='r' || (cmd=='g' && lit)) setMode(cmd,now);
    }
    const bool clearView=(cameraOnly || lit) && !moving && !headAttached && (mode=='x' || mode=='g');
    const Study::Answer seen=HeadCamera::poll(clearView);
    answerUser(a==Study::SILENT ? seen : a,now,clearView);

    if (mode=='g' && lit && !headAttached) {
        if (event==Study::TAP) brain.pressing=true;
        const RobotMotion::Move m=brain.update(e,false,now);
        const int turn=m==RobotMotion::LEFT ? -1 : m==RobotMotion::RIGHT ? 1 : 0;
        wheels(turn,-turn,now);
        if (brain.started!=RobotMotion::NONE) Serial.println(RobotMotion::actionName(brain.started));
    }
    if (flashing && now-flashAt>=600) flashing=false;
    const bool green=lamp.dim ? now%600<300 : flashing ? (now-flashAt)%300<150 : focus.running && (cameraOnly || lit);
    digitalWrite(LED_G,green ? HIGH : LOW);
    digitalWrite(LED_BUILTIN,monitor.tooClose ? HIGH : LOW);
    if (now-reported>=500) {
        reported=now;
        Serial.print(mode=='x' ? "LOCK" : mode=='g' ? "AUTO" : "TEST");
        Serial.print(cameraOnly ? "  SENSORS OFF  cm=" : lamp.dark ? "  DARK  cm=" : "  LIGHT  cm=");
        const float cm=filter.value();
        if (DistanceLogic::valid(cm)) Serial.print(cm,1);
        else Serial.print("--");
        if (lamp.dim) Serial.print("  TOO DIM");
        else if (lamp.asleep) Serial.print("  SLEEP");
        if (HeadCamera::active) Serial.print(HeadCamera::gesture.center.valid ? "  READY" : "  CENTER FACE");
        Serial.print(focus.running ? "  FOCUS " : focus.remaining==0 ? "  DONE " : "  PAUSED ");
        Serial.print((focus.remaining+999)/1000);
        Serial.println("s");
    }
}
