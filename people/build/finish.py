# finish.py TAG OUT   Saves the cleaned picture as webp in the website
import sys,numpy as np,cv2,os
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); tag,out=sys.argv[1:3]; d=cv2.imread(P+'/tex/%s_clean.png'%tag); L=lambda s:np.where(s<.04045,s/12.92,((s+.055)/1.055)**2.4); G=lambda a:np.where(a<.0031308,a*12.92,1.055*np.maximum(a,1e-6)**(1/2.4)-.055)
q=P+'/tex/%s_color.npy'%tag
if os.path.exists(q):   # folds no light reached would turn black when they open up in a movement: they get the light of the cloth right beside them, or a little if there is none
    c=np.load(q).astype('f')[:,:,::-1]; a=L(d/255.).astype('f');
    if tag=='crew': skin=((c.max(2)-c.min(2))/(c.max(2)+1e-4)>.25)&(c[...,2]>c[...,0]); a[skin]=a[skin]/np.maximum(c[skin],.02)*.74; c=c.copy(); c[skin]=.74; print('skin made cloth: %.2f%%'%(100*skin.mean()))   # no skin shows on the crew: where a bit of it peeks through the face cover it looks like cloth
    ca=c.mean(2)+1e-4; r=a.mean(2)/ca; k=(r**5+.40**5)**.2; on=(c.sum(2)>0).astype('f'); lit=np.clip((r-.05)/.25,0,1)*on; B=lambda x:cv2.GaussianBlur(x,(0,0),9)
    w=B(cv2.erode(lit,np.ones((3,3)))); near=B(np.minimum(r,1.2)*cv2.erode(lit,np.ones((3,3))))/np.maximum(w,1e-4); sure=np.clip(w*7,0,1); fill=(.40*(1-sure)+.94*near*sure)[...,None]; dark=cv2.dilate(((lit<.5)&(on>0)).astype('f'),np.ones((5,5))); t=np.clip(lit*(1-cv2.GaussianBlur(dark,(0,0),1.2)*1.1),0,1)[...,None]
    a=np.where(on[...,None]>0,a*t*(k/np.maximum(r,1e-3))[...,None]+c*fill*(1-t),a); d=(G(a).clip(0,1)*255+.5).astype('u1')
cv2.imwrite(out,d,[cv2.IMWRITE_WEBP_QUALITY,88]); print(tag,d.shape,os.path.getsize(out)//1024,'KB')
