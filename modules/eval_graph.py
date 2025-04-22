import cv2
import numpy as np
import pathlib
import os

def eval_graph(img):
    '''img - матрица'''
    
    res = 0
    
    # bgr
    diff = np.array([30, 30, 100]);
    
    # маска для траектории
    red = np.array([int('ff', 16),
                    int('55', 16),
                    int('55', 16)])
    red = np.flip(red)
    print(red-diff, red+diff)

    trajectory_mask = cv2.inRange(img, red-diff, red+diff)         
    
    hull = cv2.convexHull(trajectory_mask)
    cv2.imshow("preview", trajectory_mask)
    cv2.waitKey()

    return res

img_p = os.path.abspath("modules/test_traj.jpeg")

eval_graph(cv2.imread(img_p))

