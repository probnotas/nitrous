import sys, numpy as np, cv2
R=np.load('../renders/'+sys.argv[1]+'.npy').astype('f4'); s=np.where(R<=.0031308,R*12.92,1.055*np.clip(R,1e-6,None)**(1/2.4)-.055); cv2.imwrite('../renders/'+sys.argv[2]+'.png',(s.clip(0,1)*255+.5).astype('u1')[...,::-1])
