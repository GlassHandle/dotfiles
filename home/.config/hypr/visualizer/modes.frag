#version 330 core
in vec2 uv;
out vec4 frag;
uniform sampler2D history;
uniform int edge;
uniform vec2 size;
uniform vec3 c0,c1,c2;
uniform float weight[10];
uniform float clockTime,rainTime,head,energy,bass,beatAge,opacity,reveal;
uniform float bars,spacing,gravity,particleDecay,fps;
float sat(float x) { return clamp(x,0.,1.); }
float noise1(float a) { return fract(sin(mod(a,3171.0)*73.73)*4171.59); }
float sampleAt(float x,float delay) {
    return texture(history,vec2(clamp(x,.004,.996),fract((head+.5-delay)/256.))).r;
}
float level(float x) { return sampleAt(x,0.); }
vec3 tint(float t) {
    return mix(mix(c0,c1,smoothstep(0.,.55,t)),c2,smoothstep(.52,1.,t));
}
vec4 ink(vec3 rgb,float a) { a=sat(a); return vec4(rgb*a,a); }
float line(float d,float r) { return 1.-smoothstep(max(0.,r-.8),r+.65,abs(d)); }

vec4 spectrum(vec2 p, bool mirror, bool digital) {
    float x=(floor(p.x*bars)+.5)/bars;
    float amplitude=level(mirror?abs(x*2.-1.):x);
    float cell=size.x/bars;
    float dx=abs(fract(p.x*bars)-.5)*cell;
    float halfWidth=max(.55,.5*(cell-min(spacing,cell*.82)));
    float gap=line(dx,halfWidth);
    float y=p.y*size.y, h=amplitude*(size.y-1.);
    float r=min(halfWidth,3.);
    float endDist=length(vec2(max(dx-halfWidth+r,0.),max(y-h+r,0.)))-r;
    float a=gap*(1.-smoothstep(-.5,.65,endDist))*smoothstep(.01,.035,amplitude);
    vec3 pigment=tint(.60*x+.40*p.y);
    if(digital) {
        float block=mod(y,8.);
        a*=smoothstep(0.,.9,block)*(1.-smoothstep(5.,6.,block));
        pigment=tint(floor(y/8.)*8./size.y);
    } else {
        pigment+=vec3(.23)*line(y-h,1.6);
        a*=1.-.25*p.y;
    }
    return ink(pigment,a);
}

float contour(float x) {
    float k=min(bars,100.);
    float t=x*k, u=fract(t), v=1.-u;
    float b=floor(t)/k;
    return (v*v*v*level(b-1./k)+(4.-6.*u*u+3.*u*u*u)*level(b)
          +(4.-6.*v*v+3.*v*v*v)*level(b+1./k)+u*u*u*level(b+2./k))/6.;
}
vec4 wave(vec2 p) {
    float h=contour(p.x);
    float d=(p.y-h)*size.y;
    float strength=smoothstep(.008,.05,h);
    float a=line(d,1.4)+.35*exp(-abs(d)*.18)+.32*sat(1.-p.y/max(.001,h));
    return ink(tint(p.x)+vec3(.24)*line(d,1.5),a*strength);
}
vec4 particles(vec2 p) {
    vec4 color=vec4(0.);
    float lanes=min(size.x/6.,bars*1.35);
    for (int i=0;i<3;i++) {
        float u=p.x*lanes+float(i)*.31, col=floor(u);
        float id=col+float(i)*277.;
        float velocity=sqrt(gravity)*(.68+.55*noise1(id+13.));
        float time=clockTime*velocity+noise1(id)*5.;
        float age=fract(time), seed=id+floor(time)*11.;
        float source=sampleAt((col+.5)/lanes,min(254.,age*fps/velocity));
        float y=.055*age+.95*age*age;
        float dx=(fract(u)-.22-.56*noise1(seed+3.))*size.x/lanes;
        float d=length(vec2(dx,(p.y-y)*size.y));
        float rad=.5+2.8*source;
        float a=smoothstep(.04,.28,source)*exp(-age*particleDecay);
        color+=ink(tint(noise1(seed+23.)),a*(line(d,rad)+.28*exp(-.32*d)));
    }
    return color;
}
vec4 aurora(vec2 p) {
    vec4 color=vec4(0.);
    for(int i=0;i<3;i++) {
        float j=float(i), t=clockTime*(.48+.16*j);
        float band=level(.07+.38*j)*.64+energy*.36;
        float mid=.14+.11*j+.12*sin(7.*p.x+t+2.*j)+.065*cos(16.*p.x-t);
        mid+=band*.35+.07*contour(p.x);
        float glow=exp(-abs(p.y-mid)*mix(15.,4.,band))+.23*exp(-p.y*3.);
        color+=ink(tint(j*.46+.06),glow*sat(band*1.65)*(1.-smoothstep(.55,1.,p.y)));
    }
    return color;
}
vec4 rain(vec2 p) {
    float lanes=min(bars,size.x/8.), col=floor(lanes*p.x);
    float amp=level((col+.5)/lanes);
    vec2 grid=vec2(p.x*lanes,p.y*size.y/11.);
    float time=rainTime*(.6+noise1(col)*.72)+noise1(col+77.);
    float trail=fract(time)*1.55-p.y;
    vec2 pixel=floor(fract(grid)*vec2(7.,10.));
    float seed=col*37.+floor(grid.y)*125.+floor(time*8.);
    float bit=step(.48,noise1(seed+pixel.x+pixel.y*7.));
    if(pixel.x>4. || pixel.y>6.) bit=0.;
    float a=step(0.,trail)*exp(-trail*(6.-3.*amp))*sat(amp*2.2+energy);
    return ink(tint(fract(col*.092))+vec3(.55)*line(trail,.045),a*(.11+bit));
}
vec4 pulse(vec2 p) {
    float dist=length(vec2((p.x-.5)*2.,p.y));
    float age=beatAge*1.26;
    float ring=(1.-smoothstep(.5,1.35,age))*(exp(-abs(dist-age)*32.)
        +.42*exp(-abs(dist-age+.16)*40.));
    float glow=bass*exp(-3.*dist);
    return ink(tint(sat(dist)),(ring+glow)*(1.-smoothstep(.82,1.,p.y)));
}
vec4 waterfall(vec2 p) {
    float amp=sampleAt(p.x,p.y*min(245.,fps*3.2));
    return ink(tint(sat(amp*1.17)),sat(amp*1.75)*(1.-smoothstep(.68,1.,p.y)));
}
vec4 ambient(vec2 p) {
    float drive=sqrt(sat(1.45*energy+.55*bass));
    float drift=sin(7.*p.x-.32*clockTime);
    float x=p.x+.055*p.y*drift;
    float pool=.5+.5*cos(21.*x+1.35*drift+.48*clockTime);
    pool*=.76+.24*sin(12.*x-.56*clockTime);
    float reach=.31+.29*pool+.40*drive;
    float halo=(1.-smoothstep(0.,reach,p.y))*(.46+.54*pool);
    float rim=exp(-24.*p.y);
    float a=(.24+.75*drive)*halo+(.22+.24*drive)*rim;
    vec3 color=tint(sat(x+.12*drift));
    return ink(mix(color,vec3(1.),.22*rim),a);
}
void main(){
    vec2 p=vec2(uv.x,1.-uv.y);
    if(edge==1) p.y=1.-p.y;
    if(edge==2) p=p.yx;
    if(edge==3) p=vec2(p.y,1.-p.x);
    if(p.y>=reveal || reveal<.001) {frag=vec4(0.); return;}
    p.y/=reveal;
    vec4 color=vec4(0.);
    if(weight[0]>0.) color+=weight[0]*spectrum(p,false,false);
    if(weight[1]>0.) color+=weight[1]*wave(p);
    if(weight[2]>0.) color+=weight[2]*spectrum(p,true,false);
    if(weight[3]>0.) color+=weight[3]*particles(p);
    if(weight[4]>0.) color+=weight[4]*aurora(p);
    if(weight[5]>0.) color+=weight[5]*rain(p);
    if(weight[6]>0.) color+=weight[6]*pulse(p);
    if(weight[7]>0.) color+=weight[7]*spectrum(p,false,true);
    if(weight[8]>0.) color+=weight[8]*waterfall(p);
    if(weight[9]>0.) color+=weight[9]*ambient(p);
    frag=vec4(min(color.rgb,vec3(sat(color.a))),sat(color.a))*opacity*smoothstep(0.,.25,reveal);
}
