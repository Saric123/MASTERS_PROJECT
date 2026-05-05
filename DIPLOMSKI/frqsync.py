import numpy as np
import adi
import matplotlib.pyplot as plt
from scipy.signal import find_peaks

sampleRate = 1e6
centerFreq = 2.42e9
fRef = 80e3

n = np.arange(10000)

# Signals
s1 = np.exp(1j * 2 * np.pi * 20e3 * n / sampleRate)  # 20 kHz
s2 = np.exp(1j * 2 * np.pi * 40e3 * n / sampleRate)  # 40 kHz
s3 = np.exp(1j * 2 * np.pi * fRef * n / sampleRate)  # 80 kHz

# Combined signal
s = s1 + s2 + s3

# Scale signal to avoid clipping
s = 0.6 * s / np.max(np.abs(s))



# Time vector
t = np.arange(len(s)) / sampleRate

# ---- Time domain plot ----
plt.figure()
plt.plot(t, np.real(s), label='Real part')
plt.plot(t, np.imag(s), label='Imag part', linestyle='--')
plt.xlabel('Time (seconds)')
plt.ylabel('Amplitude')
plt.title('Time Domain Signal')
plt.legend()
plt.grid()

# ---- Frequency domain plot ----
S = np.fft.fft(s)
freqs = np.fft.fftfreq(len(s), d=1/sampleRate)

# Shift for centered spectrum
S_shifted = np.fft.fftshift(S)
freqs_shifted = np.fft.fftshift(freqs)

plt.figure()
plt.plot(freqs_shifted, 20*np.log10(np.abs(S_shifted)))
plt.xlabel('Frequency (Hz)')
plt.ylabel('Magnitude (dB)')
plt.title('Frequency Domain Signal')
plt.grid()

plt.show()

transmitter = adi.Pluto("ip:192.168.2.1")
transmitter.sample_rate = int(sampleRate)

transmitter.tx_rf_bandwidth = int(sampleRate) # filter cutoff, just set it to the same as sample rate
transmitter.tx_lo = int(centerFreq)
transmitter.tx_hardwaregain_chan0 = -80 # Increase to increase tx power, valid range is -90 to 0 dB

# Start the transmitter
transmitter.tx_cyclic_buffer = True # Enable cyclic buffers
transmitter.tx(s) # start transmitting

numSamples = 1024*1024


receiver = adi.Pluto("ip:192.168.2.2")
receiver.rx_lo = int(centerFreq)
receiver.rx_rf_bandwidth = int(sampleRate)
receiver.rx_buffer_size = numSamples
receiver.gain_control_mode_chan0 = 'manual'
receiver.rx_hardwaregain_chan0 = 0 # dB, increase to increase the receive gain, but be careful not to saturate the ADC

rx_samples = receiver.rx()


# Stop transmitting
transmitter.tx_destroy_buffer()


numSamples = len(rx_samples)

# ---- FFT and peak detection ----
y = np.fft.fftshift(np.abs(np.fft.fft(rx_samples)))

# Find peaks with prominence similar to MATLAB
peaks, properties = find_peaks(y, prominence=np.max(0.5 * y))

# Get the peak corresponding to highest frequency (like max(idx))
idx = peaks[np.argmax(peaks)]

# Frequency calculation
fReceived = (idx - numSamples/2 - 1) / numSamples * sampleRate

print(f"Tone Expected at 80 kHz, Actually Received at {fReceived/1000:.3f} kHz")

# ---- Plot spectrum ----
freqs = np.fft.fftshift(np.fft.fftfreq(numSamples, d=1/sampleRate))

plt.figure()
plt.plot(freqs, y)
plt.title(f"Tone Expected at 80 kHz, Actually Received at {fReceived/1000:.3f} kHz")
plt.xlabel("Frequency (Hz)")
plt.ylabel("Magnitude")
plt.grid()

# ---- Reshape and plot segments (like spectrumAnalyzer loop) ----
receivedSig_reshaped = rx_samples.reshape(-1, 16)

plt.figure()
for i in range(receivedSig_reshaped.shape[1]):
    segment = receivedSig_reshaped[:, i]
    Y_seg = np.fft.fftshift(np.abs(np.fft.fft(segment)))
    freqs_seg = np.fft.fftshift(np.fft.fftfreq(len(segment), d=1/sampleRate))
    plt.plot(freqs_seg, Y_seg, alpha=0.6)

plt.title("Spectrum of Segments (16 columns)")
plt.xlabel("Frequency (Hz)")
plt.ylabel("Magnitude")
plt.grid()

plt.show()