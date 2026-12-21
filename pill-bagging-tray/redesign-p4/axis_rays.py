import numpy as np

class AxisRays:
    def __init__(self,m,axis,band):
        self.band=band; perm=[a for a in range(3)if a!=axis]+[axis]
        t=m.triangles[:,:,perm]
        t=t[(t[:,:,2].min(axis=1)<=band[1])&(t[:,:,2].max(axis=1)>=band[0])]
        a,b,c=t[:,0],t[:,1],t[:,2]
        den=(b[:,1]-c[:,1])*(a[:,0]-c[:,0])+(c[:,0]-b[:,0])*(a[:,1]-c[:,1])
        good=np.abs(den)>1e-10
        self.a,self.b,self.c,self.den=a[good],b[good],c[good],den[good]
    def levels(self,u,v):
        a,b,c,d=self.a,self.b,self.c,self.den
        p=((b[:,1]-c[:,1])*(u-c[:,0])+(c[:,0]-b[:,0])*(v-c[:,1]))/d
        q=((c[:,1]-a[:,1])*(u-c[:,0])+(a[:,0]-c[:,0])*(v-c[:,1]))/d
        z=p*a[:,2]+q*b[:,2]+(1-p-q)*c[:,2]
        ok=(p>=-1e-7)&(q>=-1e-7)&(p+q<=1+1e-7)&(z>=self.band[0]-1e-6)&(z<=self.band[1]+1e-6)
        return np.unique(np.round(z[ok],6))
    def coverage(self,points):return np.array([len(self.levels(u,v))>0 for u,v in points])

