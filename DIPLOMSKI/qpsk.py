import numpy as np
import matplotlib.pyplot as plt
from task import *
from scipy.io import savemat

symbols = get_data_sym_img("fer.png")


print("BROJ SIMBOLA PO SLICI:: ", symbols.size)
# IMAMO 16 KORISNIH PODNOSIOCA I 16 PILOTSKIH PO OFDM SIMBOLU, JEDAN SIMBOL ==> JEDAN PODNOSIOC 16 SIMBOLA PO OFDM SIMBOLU
print("BROJ OFDM SIMBOLA DA BI PRENIJELI CIJELU SLIKU ::: ", symbols.size / 16)

# Plot constellation
plt.figure(figsize=(6,6))
plt.scatter(symbols.real, symbols.imag, color='blue', s=100)

# Formatting
plt.axhline(0, color='gray', linewidth=0.5)
plt.axvline(0, color='gray', linewidth=0.5)
plt.grid(True)
plt.gca().set_aspect('equal', adjustable='box')

plt.title("π/4-QPSK Constellation")
plt.xlabel("In-phase (I)")
plt.ylabel("Quadrature (Q)")

plt.show()

list = []
ofdm = np.zeros(128, dtype=np.complex64)
one_ofdm = np.zeros(32, dtype=np.complex64)
pilots = pi_by_4_qpsk_mod(np.zeros(32), 16)

center = 128 // 2
half = 32 //2
one_ofdm[0::2] = pilots
#=========================================================


for i in range(256):
    dat = symbols[i*16: i*16+16]
    one_ofdm[1::2] = dat
    

    ofdm[center - half:center] = one_ofdm[:half]
    ofdm[center + 1:center+1+half] = one_ofdm[half:]
    
    list.append(ofdm)



arr = np.array(list, dtype = np.complex64)

print("BEFORE SHIFTING:::: ", arr[7, 64], arr[7, 65], arr[7, 63])
arrShifted = np.fft.ifftshift(arr,  axes=1)
print("AFTER SHIFTING:::: ", arrShifted[7, 0], arrShifted[7,1], arrShifted[7, 127])
arrAfterIfft = np.fft.ifft(arrShifted, axis=1)

result = np.concatenate([arrAfterIfft[:, -16:], arrAfterIfft], axis=1)
print(result[0,0:10])
print(np.shape(result))
print(type(result))

preambule = np.zeros(128, dtype=np.complex64)
center = 128 // 2
half = 32 // 2
preambule1 = pi_by_4_qpsk_mod(np.zeros(64), 32)

preambule[center - half:center] = preambule1[:half]
preambule[center + 1:center+1+half] = preambule1[half:]

preambule = preambule.reshape((1, 128))

preambule = np.fft.ifft(np.fft.ifftshift(preambule))
preambule = np.concatenate([preambule[:, -16:], preambule], axis=1)

print(np.shape(preambule))
print(preambule[0,1])
preambule = np.concatenate([preambule, preambule], axis=0)
print(np.shape(preambule))
#print(np.shape(preambule))
#print(type(preambule))

wholeSignal = np.concatenate([preambule, result], axis=0)

print(np.shape(wholeSignal))
print(type(wholeSignal))

wholeSignal =  wholeSignal.flatten()
assert len(wholeSignal) == 37152
print(wholeSignal[1])

savemat("data.mat", {"data": wholeSignal})



bits = qpsk_demod_robust(symbols)

bits_to_image(bits)