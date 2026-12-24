#pragma once
#include "StudyBuddy.h"
#include "StreamIO.h"
#include "VideoStream.h"
#include "NNFaceDetection.h"
#include "FreeRTOS.h"
#include "queue.h"

// RGB 僅供板上推論。背景回呼只傳最新一筆姿勢，只有 loop 控制馬達。
namespace HeadCamera {
struct Frame { Study::Pose pose; uint32_t at; };
QueueHandle_t inbox = nullptr;
VideoSetting rgb(576,320,10,VIDEO_RGB,0);
NNFaceDetection detector;
StreamIO stream(1,1);
Study::Gestures gesture;
bool active=false, initialized=false, failed=false;

void receive(std::vector<FaceDetectionResult> results) {
    Frame frame{{},millis()};
    if (results.size()==1 && results[0].score()>=65) {
        float x[5],y[5];
        for (int i=0;i<5;++i) {
            x[i]=results[0].xFeature(i)*576;
            y[i]=results[0].yFeature(i)*320;
        }
        frame.pose=Study::poseOf(x,y);
    }
    xQueueOverwrite(inbox,&frame);
}
void reset() {
    gesture=Study::Gestures{};
    if (inbox) xQueueReset(inbox);
}
void start() {
    if (failed) { Serial.println("CAM ERROR | reset board"); return; }
    if (!initialized) {
        inbox=xQueueCreate(1,sizeof(Frame));
        if (!inbox) { Serial.println("CAM MEMORY ERROR");return; }
        Camera.configVideoChannel(3,rgb);
        Camera.videoInit();
        detector.configVideo(rgb);
        detector.setResultCallback(receive);
        detector.modelSelect(FACE_DETECTION,NA_MODEL,DEFAULT_SCRFD,NA_MODEL);
        detector.begin();
        stream.registerInput(Camera.getStream(3));
        stream.setStackSize();
        stream.setTaskPriority();
        stream.registerOutput(detector);
        if (stream.begin()!=0) {failed=true;Serial.println("CAM ERROR | reset board");return;}
        initialized=true;
    }
    if (!active) Camera.channelBegin(3);
    active=true;
    reset();
    Serial.println("CAM ON | face forward");
}
void stop() {
    if (active) Camera.channelEnd(3);
    active=false;
    reset();
    Serial.println("CAM OFF");
}
Study::Answer poll(bool clearView) {
    if (!active) return Study::SILENT;
    Frame f;
    const bool fresh=xQueueReceive(inbox,&f,0)==pdTRUE;
    const uint32_t now=millis();
    if (!clearView || (fresh && now-f.at>300)) {
        gesture=Study::Gestures{};
        return Study::SILENT;
    }
    if (!fresh) {
        if (now-gesture.last>450) gesture=Study::Gestures{};
        return Study::SILENT;
    }
    const bool ready=gesture.center.valid;
    const Study::Answer a=gesture.update(f.pose,f.at);
    if (!ready && gesture.center.valid) Serial.println("READY");
    return a;
}
}
