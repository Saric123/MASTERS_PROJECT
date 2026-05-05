import numpy as np
import adi
import matplotlib.pyplot as plt

sample_rate = 1e6 # Hz
center_freq = 915e6 # Hz
num_samps = 1024 * 100

transmitter = adi.Pluto("ip:192.168.2.1")
transmitter.sample_rate = int(sample_rate)

# Config Tx
transmitter.tx_rf_bandwidth = int(sample_rate) # filter cutoff, just set it to the same as sample rate
transmitter.tx_lo = int(center_freq)
transmitter.tx_hardwaregain_chan0 = -80 # Increase to increase tx power, valid range is -90 to 0 dB

# Config Rx
receiver = adi.Pluto("ip:192.168.2.2")
receiver.sample_rate = int(sample_rate)
receiver.rx_lo = int(center_freq)
receiver.rx_rf_bandwidth = int(sample_rate)
receiver.rx_buffer_size = num_samps
receiver.gain_control_mode_chan0 = 'manual'
receiver.rx_hardwaregain_chan0 = 0 # dB, increase to increase the receive gain, but be careful not to saturate the ADC

f_tone = 300e3
N = 1024 * 100

t = np.arange(N)/ sample_rate

iq = np.exp(2j * np.pi * f_tone * t)

iq = iq * 0.5
'''
# Plot time domain before transmition
plt.title("BEFORE")
plt.figure(0)
plt.plot(np.real(iq), label="I (real)")
plt.plot(np.imag(iq), label="Q (imag)")
plt.xlabel("Time")
plt.show()

fft = np.fft.fftshift(np.fft.fft(iq))
freqs = np.fft.fftshift(np.fft.fftfreq(len(iq), 1/sample_rate))

plt.plot(freqs, 20*np.log10(np.abs(fft)+1e-12))
plt.title("Spectrum")
plt.show()
'''





# Start the transmitter
transmitter.tx_cyclic_buffer = True # Enable cyclic buffers
transmitter.tx(iq) # start transmitting

# Clear buffer just to be safe
for i in range (0, 10):
    raw_data = receiver.rx()

# Receive samples
rx_samples = receiver.rx()
print(len(rx_samples))

# Stop transmitting
transmitter.tx_destroy_buffer()

'''
rx_samples = rx_samples / np.max(np.abs(rx_samples))
# Plot time domain
plt.figure(0)
plt.plot(np.real(rx_samples), label="I (real)")
plt.plot(np.imag(rx_samples), label="Q (imag)")
plt.xlabel("Time")
plt.show()
'''
# FFT
#rx_samples = rx_samples - np.mean(rx_samples)
fft = np.fft.fftshift(np.fft.fft(rx_samples))
freqs = np.fft.fftshift(np.fft.fftfreq(len(rx_samples), 1/sample_rate))

# magnitude in dB
fft_db = 20 * np.log10(np.abs(fft) + 1e-12)

plt.figure()
plt.plot(freqs, fft_db)
plt.title("Frequency Domain (Spectrum)")
plt.xlabel("Frequency (Hz)")
plt.ylabel("Magnitude (dB)")
plt.grid()
plt.show()
