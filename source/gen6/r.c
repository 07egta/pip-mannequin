#include <math.h>
#include <stdlib.h>
#include <string.h>
// tri raster: v[ntri*9] screen x,y,depth ; n[ntri*9]; id per tri -> zbuf, normal buf, id buf
void raster(int nt,const float*v,const float*nr,const int*id,int W,int H,float*z,float*N,int*I){
 for(int t=0;t<nt;t++){const float*a=v+9*t,*b=a+3,*c=a+6;const float*na=nr+9*t;
  float ar=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]); if(fabsf(ar)<1e-9f)continue;
  int x0=floorf(fminf(a[0],fminf(b[0],c[0]))),x1=ceilf(fmaxf(a[0],fmaxf(b[0],c[0])));
  int y0=floorf(fminf(a[1],fminf(b[1],c[1]))),y1=ceilf(fmaxf(a[1],fmaxf(b[1],c[1])));
  if(x0<0)x0=0;if(y0<0)y0=0;if(x1>=W)x1=W-1;if(y1>=H)y1=H-1;
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float px=x+.5f,py=y+.5f;
   float w0=((b[0]-px)*(c[1]-py)-(b[1]-py)*(c[0]-px))/ar,w1=((c[0]-px)*(a[1]-py)-(c[1]-py)*(a[0]-px))/ar,w2=1-w0-w1;
   if(w0<-1e-4f||w1<-1e-4f||w2<-1e-4f)continue;
   float d=w0*a[2]+w1*b[2]+w2*c[2];int k=y*W+x;
   if(d<z[k]){z[k]=d;if(N){for(int j=0;j<3;j++)N[3*k+j]=w0*na[j]+w1*na[3+j]+w2*na[6+j];I[k]=id[t];}}}}}
void ssao(int W,int H,const float*z,float*o,float R,float s){ // s px per mm
 float dirs[24][2];for(int i=0;i<24;i++){float a=i*2.39996f,r=sqrtf((i+.5f)/24);dirs[i][0]=cosf(a)*r;dirs[i][1]=sinf(a)*r;}
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){int k=y*W+x;if(z[k]>1e8f){o[k]=1;continue;}
  float occ=0;for(int i=0;i<24;i++){int X=x+dirs[i][0]*R*s,Y=y+dirs[i][1]*R*s;if(X<0||Y<0||X>=W||Y>=H)continue;float d=z[k]-z[Y*W+X];float r=R*sqrtf((i+.5f)/24);
   if(d>0.15f){float e=d/r; if(e>1)e=1; if(d>4*R)e*=.35f; occ+=e;}}
  o[k]=1-occ/24;}}
