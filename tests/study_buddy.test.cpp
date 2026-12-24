#include "../Chick_Light/StudyBuddy.h"
using namespace Study;
constexpr Pose mid(0,.50f,true), down(0,.65f,true), left(-.21f,.5f,true), right(.22f,.48f,true);
constexpr float px[]={141,181,161,146,176}, py[]={90,90,108,126,126};
static_assert(poseOf(px,py).valid && poseOf(px,py).pitch==.5f && poseOf(px,py).yaw==0, "nose at center");
constexpr float small[]={140,159,150,145,155};
static_assert(!poseOf(small,py).valid, "too small");
constexpr Gestures ready(int n=10) {
    Gestures g{};
    for(int i=1;i<=n;++i) g.update(mid,i*100);
    return g;
}
static_assert(!ready(9).center.valid && ready().center.valid,"10 stable frames");
constexpr Answer motion(Pose first, Pose second, uint32_t t=1500) {
    Gestures g=ready();
    g.update(first,1100);
    g.update(first,1200);
    g.update(second,1300);
    g.update(second,1400);
    g.update(mid,t);
    return g.update(mid,t+100);
}
static_assert(motion(down,down)==YES,"nod");
static_assert(motion(left,right)==NO && motion(right,left)==NO,"shake both directions");
static_assert(motion(left,left)==SILENT && motion(mid,mid)==SILENT,"glance or idle");
static_assert(motion(down,Pose{})==SILENT && motion(down,down,1900)==SILENT,"invalid or stale");
constexpr bool noSecondNod() {
    Gestures g=ready();
    for(int i=0;i<2;++i) {
        g.update(down,1100+400*i); g.update(down,1200+400*i);
        g.update(mid,1300+400*i);
        if(g.update(mid,1400+400*i)!=(i?SILENT:YES)) return false;
    }
    return true;
}
static_assert(noSecondNod(),"cooldown");
constexpr LampEvent shade(uint32_t len,bool here=true) {
    Lamp l{};
    l.update(true,here,0);
    if(len>=150) l.update(true,here,150);
    l.update(false,here,len);
    return l.update(false,here,len+150);
}
static_assert(shade(100)==QUIET && shade(250)==QUIET && shade(2000)==QUIET,"ignore short flicker and long cover");
static_assert(shade(300)==TAP && shade(1000)==TAP && shade(1800)==TAP,"single tap");
constexpr bool darkRoom(bool here) {
    Lamp l{};
    l.update(true,here,0);
    l.update(true,here,150);
    if(l.update(true,here,5149)!=QUIET) return false;
    if(l.update(true,here,5150)!=(here ? TOO_DIM : REST)) return false;
    if(l.update(false,here,5200)!=QUIET || l.update(false,here,5350)!=QUIET) return false;
    if(l.update(false,here,7349)!=QUIET) return false;
    return l.update(false,here,7350)==(here?RESTORED:WAKE) && !l.dim && !l.asleep;
}
static_assert(darkRoom(true) && darkRoom(false),"presence and 2 second recovery");
constexpr bool seatedLater() {
    Lamp l{};
    l.update(true,false,0);l.update(true,false,150);l.update(true,false,5150);
    l.update(true,true,6000);
    return l.update(true,true,6999)==QUIET && l.update(true,true,7000)==TOO_DIM;
}
static_assert(seatedLater(),"seat stabilizes");
constexpr bool pomodoro() {
    Focus f{};
    f.answer(YES,0);
    f.tick(1000);f.answer(YES,1000);
    f.tick(2000);f.answer(NO,2000);
    f.tick(9000);
    if(f.running || f.remaining!=1498000) return false;
    f.answer(YES,9000);
    if(f.tick(1506999) || !f.tick(1507000) || f.tick(1508000)) return false;
    f.answer(YES,1509000);
    return f.remaining==1500000 && f.running;
}
static_assert(pomodoro(),"25 min, pause, resume, finish once, restart");
constexpr bool rollover() {
    Focus f{};
    f.answer(YES,0xfffffff0UL);
    f.tick(16);
    return f.remaining==Focus::LENGTH-32;
}
static_assert(rollover(),"wrap-safe clock");
