#include <math.h>
/* v[i] = smallest value of the field g (grid N, origin o0, step S; outside = 9) seen by point i over all nm placements (3x4, point -> field frame) */
void sweep(long n,const float*P,const float*g,const int*N,const float*o0,float S,int nm,const float*M,float*v){
 long A=(long)N[1]*N[2],B=N[2];
#pragma omp parallel for schedule(dynamic,1024)
 for(long i=0;i<n;i++){float x=P[3*i],h=P[3*i+1],z=P[3*i+2],b=9;
  for(int k=0;k<nm;k++){const float*m=M+12*k; float fx=(m[0]*x+m[1]*h+m[2]*z+m[3]-o0[0])/S; int ix=floorf(fx); if(ix<0||ix>=N[0]-1)continue;
   float fh=(m[4]*x+m[5]*h+m[6]*z+m[7]-o0[1])/S; int ih=floorf(fh); if(ih<0||ih>=N[1]-1)continue;
   float fz=(m[8]*x+m[9]*h+m[10]*z+m[11]-o0[2])/S; int iz=floorf(fz); if(iz<0||iz>=N[2]-1)continue;
   const float*c=g+ix*A+ih*B+iz; if(c[0]>b+1.8f*S)continue; fx-=ix;fh-=ih;fz-=iz;
   float u=(c[0]*(1-fz)+c[1]*fz)*(1-fh)+(c[B]*(1-fz)+c[B+1]*fz)*fh,w=(c[A]*(1-fz)+c[A+1]*fz)*(1-fh)+(c[A+B]*(1-fz)+c[A+B+1]*fz)*fh;
   u=u*(1-fx)+w*fx; if(u<b)b=u;}
  v[i]=b;}}
