from PIL import Image
import numpy as np

im = Image.open("scratch/screened_images/PMC10781019_cureus-0015-00000050339-i01.jpg")
arr = np.array(im)
print("Mean R, G, B:", np.mean(arr[:,:,0]), np.mean(arr[:,:,1]), np.mean(arr[:,:,2]))
print("Corner 10x10 R,G,B:", arr[:5, :5, :])
print("Middle 5x5 R,G,B:", arr[270:275, 370:375, :])
