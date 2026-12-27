import cv2,sys,numpy as np
o,h,*f=sys.argv[1:]; h=int(h); I=[cv2.imread(x) for x in f]; cv2.imwrite(o,np.hstack([cv2.resize(i,(i.shape[1]*h//i.shape[0],h),interpolation=cv2.INTER_AREA) for i in I]))
