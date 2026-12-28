// Orthographic visibility integration. The unit of both depth and bias is one metre.
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <fstream>
#include <vector>
#include <array>
#include <string>
using namespace std;
struct P {
    float x,y,z;
    float dot(P t) const {return x*t.x+y*t.y+z*t.z;}
    P cross(P t) const {return {y*t.z-z*t.y,z*t.x-x*t.z,x*t.y-y*t.x};}
};
struct V {P p,n; float u,v;};
struct T {int a,b,c;};
template<typename A> vector<A> load(const string &file) {
    ifstream in(file,ios::binary|ios::ate);
    if(!in) throw runtime_error(file);
    vector<A> a(size_t(in.tellg())/sizeof(A));in.seekg(0);
    in.read((char*)a.data(),a.size()*sizeof(A));return a;
}
int main(int argc,char**argv) {
    auto vs=load<V>("work/v.bin");auto ts=load<T>("work/f.bin");
    auto omit=load<unsigned char>("work/omit.bin");
    const int N=argc>1?atoi(argv[1]):64;
    const int W=2048;
    vector<P> pr(vs.size());
    vector<float> light(vs.size()),sum(vs.size()),buf(W*W);
    for (int pass=0;pass<N;pass++) {
        float y=1.f-2.f*(pass+.5f)/N,a=pass*2.3999632f,r=sqrtf(1-y*y);
        P d{r*cosf(a),y,r*sinf(a)},u{-sinf(a),0,cosf(a)},v=d.cross(u);
        fill(buf.begin(),buf.end(),-1000.f);
        for(size_t i=0;i<vs.size();i++){
            P p=vs[i].p;p.y-=3.5;p.z-=4;
            pr[i]={p.dot(u)*35+1024,p.dot(v)*35+1024,p.dot(d)};
        }
        for(size_t i=0;i<ts.size();i++){
            if(omit[i]) continue;
            auto t=ts[i];P p=pr[t.a],q=pr[t.b],s=pr[t.c];
            float x1=q.x-p.x,y1=q.y-p.y,x2=s.x-p.x,y2=s.y-p.y,det=x1*y2-x2*y1;
            if(fabs(det)<.0001)continue;
            int ax=max(0,(int)ceilf(min({p.x,q.x,s.x}))), bx=min(W-1,(int)max({p.x,q.x,s.x}));
            int ay=max(0,(int)ceilf(min({p.y,q.y,s.y}))), by=min(W-1,(int)max({p.y,q.y,s.y}));
            float inv=1/det;
            for(int j=ay;j<=by;j++)for(int k=ax;k<=bx;k++){
                float b=((k-p.x)*y2-(j-p.y)*x2)*inv,c=((j-p.y)*x1-(k-p.x)*y1)*inv;
                if(b>=0&&c>=0&&b+c<=1){
                    float &z=buf[W*j+k];z=max(z,p.z+b*(q.z-p.z)+c*(s.z-p.z));
                }
            }
        }
        for(size_t i=0;i<vs.size();i++){
            auto p=pr[i];float w=vs[i].n.dot(d);if(w<=0)continue;
            int j=int(p.y+.5f),k=int(p.x+.5f);if(j<0||k<0||j>=W||k>=W)continue;
            float delta=buf[j*W+k]-p.z;
            float visibility=delta*w<.024f?1.f:.08f;
            light[i]+=w*visibility;sum[i]+=w;
        }
    }
    ofstream out("work/ao.bin",ios::binary);
    for(size_t i=0;i<vs.size();i++){
        float open=(light[i]+.2f)/(sum[i]+.2f);
        float level=.38f+.62f*sqrtf(open);
        out.put((unsigned char)roundf(min(1.f,level)*255));
    }
}
