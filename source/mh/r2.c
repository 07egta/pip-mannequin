#include <stdlib.h>
#include <math.h>
#include <string.h>
// scanline occupancy along axis A for grid nx,ny,nz (x fastest order [x][y][z] row-major: idx = (ix*ny+iy)*nz+iz)
static int cmpf(const void*a,const void*b){float d=*(float*)a-*(float*)b;return d<0?-1:d>0;}
void occ(int nt,const float*t,const int*n,const float*o,float h,int ax,signed char*vote){
 int u=(ax+1)%3,v=(ax+2)%3; int nu=n[u],nv=n[v],na=n[ax]; int M=24;
 float*C=malloc(sizeof(float)*nu*nv*M);int*K=calloc(nu*nv,sizeof(int));
 for(int i=0;i<nt;i++){const float*p=t+9*i; float U[3],V[3],A[3];for(int k=0;k<3;k++){U[k]=(p[3*k+u]-o[u])/h+1.7e-4f;V[k]=(p[3*k+v]-o[v])/h+2.3e-4f;A[k]=(p[3*k+ax]-o[ax])/h;}
  float ar=(U[1]-U[0])*(V[2]-V[0])-(V[1]-V[0])*(U[2]-U[0]);if(fabsf(ar)<1e-12f)continue;
  int u0=ceilf(fminf(U[0],fminf(U[1],U[2]))),u1=floorf(fmaxf(U[0],fmaxf(U[1],U[2]))),v0=ceilf(fminf(V[0],fminf(V[1],V[2]))),v1=floorf(fmaxf(V[0],fmaxf(V[1],V[2])));
  if(u0<0)u0=0;if(v0<0)v0=0;if(u1>=nu)u1=nu-1;if(v1>=nv)v1=nv-1;
  for(int a=u0;a<=u1;a++)for(int b=v0;b<=v1;b++){
   float w0=((U[1]-a)*(V[2]-b)-(V[1]-b)*(U[2]-a))/ar,w1=((U[2]-a)*(V[0]-b)-(V[2]-b)*(U[0]-a))/ar,w2=1-w0-w1;
   if(w0<0||w1<0||w2<0)continue;int k=a*nv+b;if(K[k]<M)C[k*M+K[k]++]=w0*A[0]+w1*A[1]+w2*A[2];}}
 int st[3];st[0]=n[1]*n[2];st[1]=n[2];st[2]=1;
 for(int a=0;a<nu;a++)for(int b=0;b<nv;b++){int k=a*nv+b,m=K[k];if(m<2)continue;if(m&1)continue;qsort(C+k*M,m,sizeof(float),cmpf);
  for(int j=0;j+1<m;j+=2){int s=ceilf(C[k*M+j]),e=floorf(C[k*M+j+1]);if(s<0)s=0;if(e>=na)e=na-1;for(int q=s;q<=e;q++)vote[(size_t)a*st[u]+(size_t)b*st[v]+(size_t)q*st[ax]]++;}}
 free(C);free(K);}
