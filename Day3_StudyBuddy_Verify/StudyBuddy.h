#pragma once
#include <stdint.h>

// 不依賴相機、Arduino 或時鐘，方便用時間序列測試。
namespace Study {
#if __cplusplus >= 201402L
#define STUDY_FN constexpr
#else
#define STUDY_FN inline
#endif
STUDY_FN float mag(float x) { return x < 0 ? -x : x; }
enum Answer : uint8_t { SILENT, YES, NO };
struct Pose {
    float yaw, pitch;
    bool valid;
    constexpr Pose(float a=0, float b=0, bool ok=false):yaw(a),pitch(b),valid(ok) {}
};

// SCRFD 左右眼、鼻尖、兩側嘴角。以眼距和眼口距正規化，忽略整張臉的平移與縮放。
STUDY_FN Pose poseOf(const float *x, const float *y) {
    for (int i=0; i<5; ++i)
        if (!(x[i]>=0 && x[i]<=576 && y[i]>=0 && y[i]<=320)) return {};
    const float dx=x[1]-x[0], dy=y[1]-y[0], d2=dx*dx+dy*dy;
    if (mag(dx)<22 || mag(dy)>0.45f*mag(dx)) return {};
    const float ex=(x[0]+x[1])/2, ey=(y[0]+y[1])/2;
    const float nx=x[2]-ex, ny=y[2]-ey;
    const float mx=(x[3]+x[4])/2-ex, my=(y[3]+y[4])/2-ey;
    const float span=dx*my-dy*mx;
    if (my<12 || mag(span)<0.42f*d2 || mag(span)>1.9f*d2) return {};
    const float yaw=(nx*dx+ny*dy)/d2, pitch=(dx*ny-dy*nx)/span;
    if (mag(yaw)>0.68f || pitch<0.04f || pitch>0.98f) return {};
    return Pose{yaw,pitch,true};
}

struct Gestures {
    Pose center{};
    uint8_t samples=0, hits=0, returns=0;
    int8_t phase=0, candidate=0; // 2 低頭，+/-1 左右，3 已經過兩側
    uint32_t last=0, since=0, done=0;
    bool cooling=false;
    STUDY_FN void clearMotion() { phase=candidate=0; hits=returns=0; }
    STUDY_FN Answer update(Pose p, uint32_t now) {
        if (now-last>450) *this=Gestures{};
        if (!p.valid) {
            clearMotion();
            if (!center.valid) samples=0;
            return SILENT;
        }
        last=now;
        if (!center.valid) {
            if (mag(p.yaw)>0.16f || p.pitch<0.24f || p.pitch>0.82f) {samples=0;return SILENT;}
            if (samples && (mag(p.yaw-center.yaw)>0.065f || mag(p.pitch-center.pitch)>0.055f)) samples=0;
            center.yaw=(center.yaw*samples+p.yaw)/(samples+1);
            center.pitch=(center.pitch*samples+p.pitch)/(samples+1);
            center.valid=(++samples>=10);
            return SILENT;
        }
        const float a=p.yaw-center.yaw, b=p.pitch-center.pitch;
        const bool middle=mag(a)<0.075f && mag(b)<0.06f;
        if (cooling) {
            if (now-done>=1400 && middle) cooling=false;
            return SILENT;
        }
        if (phase && now-since>1800) {
            clearMotion(); cooling=true; done=now;
            return SILENT;
        }
        if (phase==2 || phase==3) {
            if (phase==2 && mag(a)>0.15f) { clearMotion(); return SILENT; }
            if (!middle) returns=0;
            else if (++returns>=2) {
                const Answer result=phase==2 ? YES : NO;
                clearMotion(); cooling=true; done=now;
                return result;
            }
            return SILENT;
        }
        const int8_t direction = mag(a)>0.14f ? (a>0 ? 1 : -1) :
            (mag(a)<0.095f && b>0.10f ? 2 : 0);
        if (!direction) { hits=0; return SILENT; }
        if (direction!=candidate) {candidate=direction;hits=0;}
        if (hits<2) ++hits;
        if (hits<2) return SILENT;
        if (!phase) { phase=direction; since=now; }
        else if (phase==-direction) phase=3;
        return SILENT;
    }
};

enum LampEvent : uint8_t { QUIET, TAP, TOO_DIM, REST, WAKE, RESTORED };
struct Lamp {
    bool dark=false, pending=false, dim=false, asleep=false, checking=false, seated=false;
    uint32_t changed=0, covered=0, clearAt=0, satAt=0;
    STUDY_FN LampEvent update(bool rawDark, bool occupied, uint32_t now) {
        if (occupied!=seated) { seated=occupied; satAt=now; }
        if (rawDark!=pending) {pending=rawDark;changed=now;}
        if (pending!=dark && now-changed>=150) {
            dark=pending;
            if (dark) {covered=now;checking=false;}
            else if (dim || asleep || now-covered>=5000) {checking=true;clearAt=now;}
            else if (now-covered>=300 && now-covered<=1800) return TAP;
        }
        if (dark && now-covered>=5000) {
            if (seated && now-satAt>=1000 && !dim) {
                dim=true;asleep=false;return TOO_DIM;
            }
            if (!seated && !asleep) {asleep=true;dim=false;return REST;}
        }
        if (!dark && !pending && checking && now-clearAt>=2000) {
            const bool improved=dim;
            checking=dim=asleep=false;
            return improved ? RESTORED : WAKE;
        }
        return QUIET;
    }
};

struct Focus {
    static constexpr uint32_t LENGTH=25UL*60*1000;
    uint32_t remaining=LENGTH, last=0;
    bool running=false;
    STUDY_FN bool tick(uint32_t now) {
        const uint32_t elapsed=now-last; last=now;
        if (!running) return false;
        if (elapsed<remaining) {remaining-=elapsed;return false;}
        remaining=0; running=false;return true;
    }
    STUDY_FN void answer(Answer a,uint32_t now) {
        if (a==YES && !running) {if (!remaining) remaining=LENGTH; last=now; running=true;}
        if (a==NO) running=false;
    }
};
#undef STUDY_FN
}
