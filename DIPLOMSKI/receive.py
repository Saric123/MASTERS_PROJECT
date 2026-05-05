from scipy.io import loadmat
import numpy as np
import scipy
from task import *
from scipy.signal import correlate
import matplotlib.pyplot as plt
from scipy.signal import find_peaks
from scipy.interpolate import PchipInterpolator
from scipy.interpolate import CubicSpline
data = loadmat('receivedSig.mat')

print(data.keys())


signal = data['receivedOFDMSignal']

print(np.shape(signal))
print(type(signal))
plt.scatter(signal.real, signal.imag, s=2)
plt.show()
#=====================================================================================
# STARTING SIGNAL PROCESSING OF RECEIVED OFDM SIGNAL (LEC GOU)
#=====================================================================================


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
preambule = np.concatenate([preambule, preambule], axis=1)

print(np.shape(preambule))


#-------------------------------------------------------------------------

signal = signal.flatten()
preambule = preambule.flatten()

corr = correlate(signal, preambule.conj(), mode='valid', method='fft')
start_index = np.argmax(np.abs(corr))
peak_idx = np.argmax(abs(corr))


plt.figure()
plt.plot(abs(corr))
plt.plot(peak_idx, abs(corr)[peak_idx], 'ro')  # mark peak
plt.title("Correlation with Peak")
plt.xlabel("Lag index")
plt.ylabel("|corr|")
plt.grid(True)
plt.show()

print("Peak at index:", peak_idx)


peaks, properties = find_peaks(np.abs(corr), height=0.12)
print("NUMBER OF PEAKS DETECTED:: ", len(peaks))
print(peaks)


Whole_data = signal[peak_idx+288:peak_idx+288 + 36864]

pilot_idx = [1,3,5,7,9,11,13,15, 112,114,116,118,120,122,124,126]

Xp = (1+1j)/np.sqrt(2)
N = 128
imageSymbols = []   # list, not numpy array
allCarriers = np.arange(128)
# data carriers are all remaining carriers
dataCarriers = np.delete(allCarriers, pilot_idx)
pilot_idx = np.array(pilot_idx)
for i in range(256):
    sig = Whole_data[144*i: 144*i + 144]
    ofdm = sig[16:]
    fftofdm = np.fft.fft(ofdm)

    pilots = fftofdm[pilot_idx]
    Hest_at_pilots = pilots / Xp
    N = 128
    half = N // 2

    pilot_idx_centered = (pilot_idx + N//2) % N
    idx = np.argsort(pilot_idx_centered)
    pilot_idx_centered = pilot_idx_centered[idx]
    Hest_at_pilots = Hest_at_pilots[idx]

    cs = CubicSpline(pilot_idx_centered, Hest_at_pilots, extrapolate=True)
    Hest = cs(allCarriers)
    

    equalized = fftofdm / Hest

    eq = equalized[dataCarriers]

    imageSymbols.append(eq)

imageSymbols = np.array(imageSymbols, dtype=np.complex64)
print("NUMBER OF SIMBOLS : ", len(imageSymbols))
imageSymbols = imageSymbols / np.mean(np.abs(imageSymbols))
# Plot constellation
plt.figure(figsize=(6,6))
plt.scatter(imageSymbols.real, imageSymbols.imag, color='blue', s=100)

# Formatting
plt.axhline(0, color='gray', linewidth=0.5)
plt.axvline(0, color='gray', linewidth=0.5)
plt.grid(True)
plt.gca().set_aspect('equal', adjustable='box')

plt.title("π/4-QPSK Constellation BEFORE HARD DECISION")
plt.xlabel("In-phase (I)")
plt.ylabel("Quadrature (Q)")

plt.show()



const = np.array([
    np.exp(1j*np.pi/4),     # 00
    np.exp(1j*3*np.pi/4),   # 01
    np.exp(-1j*3*np.pi/4),  # 11
    np.exp(-1j*np.pi/4)     # 10
])


# reshape for broadcasting
distances = np.abs(imageSymbols[:, None] - const[None, :])  # shape (4096, 4)

# index of nearest constellation point
indices = np.argmin(distances, axis=1)
iq_reconstructed = const[indices]
# Plot constellation
plt.figure(figsize=(6,6))
plt.scatter(iq_reconstructed.real, iq_reconstructed.imag, color='blue', s=100)

# Formatting
plt.axhline(0, color='gray', linewidth=0.5)
plt.axvline(0, color='gray', linewidth=0.5)
plt.grid(True)
plt.gca().set_aspect('equal', adjustable='box')

plt.title("π/4-QPSK Constellation AFTER HARD DECISION")
plt.xlabel("In-phase (I)")
plt.ylabel("Quadrature (Q)")

plt.show()

bits = qpsk_demod_robust(imageSymbols)

bits_to_image(bits)
