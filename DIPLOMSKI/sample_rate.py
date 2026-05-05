from PIL import Image
import numpy as np

#converts 32x32 pixel image to bitstream
def image_to_bitstream(path):
    img = Image.open(path).convert('L').resize((32, 32))
    pixels = list(img.getdata())
    bitstream = ''.join(format(p, '08b') for p in pixels)
    return bitstream

#converts bitstream to 32x32 pixel image
def bitstream_to_image(bitstream):
    # Split into 8-bit chunks
    bytes_list = [bitstream[i:i+8] for i in range(0, len(bitstream), 8)]
    
    # Convert to integers
    pixels = [int(b, 2) for b in bytes_list]
    
    # Reshape to 32x32
    arr = np.array(pixels, dtype=np.uint8).reshape((32, 32))
    
    # Create image
    img = Image.fromarray(arr, mode='L')
    return img

# --- Usage ---
#bitstream = image_to_bitstream("fer.png")
#print(len(bitstream))

#reconstructed_img = bitstream_to_image(bitstream)
#reconstructed_img.show()   # displays the image
#reconstructed_img.save("after.png")

d = np.zeros(128, dtype=np.complex64)
print(d[0:10])