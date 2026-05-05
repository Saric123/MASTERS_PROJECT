from PIL import Image
import numpy as np

# configuration of OFDM parameters

fc = 868e6      # centralna frekvencija 
B = 1e6         # širina frekvencijskog pojasa
df = 30e3       # razmak između podnosioca
# 16 pilota i 16 korisnih podnosioca
N = 32          # broj podnosioca OFDM simbola

Fs = 3.84e6     # frekvencija podnosioca

def pi_by_4_qpsk_mod(bits, n=4096):
    """
    π/4-QPSK modulation

    Parameters:
        bits (array-like): Input bit stream (length must be even)

    Returns:
        symbols (np.array): Complex modulated symbols
    """
    bits = np.array(bits)
    if len(bits) % 2 != 0:
        raise ValueError("Number of bits must be even.")

    # Bit pairs → phase shifts (Gray coding)
    bit_pairs = bits.reshape(-1, 2)
    phase_map = {
        (0, 0): np.pi/4,
        (0, 1): 3*np.pi/4,
        (1, 1): -3*np.pi/4,
        (1, 0): -np.pi/4
    }

    # Initialize
    symbols = np.zeros(n, dtype=np.complex64)
    current_phase = 0  # Differential encoding

    for i, pair in enumerate(bit_pairs):
        pair_tuple = tuple(pair)
        delta_phase = phase_map[pair_tuple]

        current_phase = delta_phase

        symbol = np.exp(1j * current_phase)
        symbol = complex(symbol)
        symbols[i] = symbol
    return symbols


def get_data_sym_img(image_file): 
    img = Image.open(image_file).convert('L').resize((32, 32)) 
    img_array = np.array(img, dtype=np.uint8)
    data_bits = np.unpackbits(img_array.flatten())
# np.unpackbits() vraća bitove u big-endian redoslijedu po bajtu
    data_symbols = pi_by_4_qpsk_mod(data_bits) #PI/4-QPSK modulacija
    return data_symbols



def qpsk_demod_robust(symbols):
    const = np.array([
        np.exp(1j*np.pi/4),     # 00
        np.exp(1j*3*np.pi/4),   # 01
        np.exp(-1j*3*np.pi/4),  # 11
        np.exp(-1j*np.pi/4)     # 10
    ])

    bit_map = [
        (0, 0),
        (0, 1),
        (1, 1),
        (1, 0)
    ]

    bits = []

    for s in symbols:
        idx = np.argmin(np.abs(s - const))
        bits.extend(bit_map[idx])

    return np.array(bits)


def bits_to_image(data_bits, image_shape=(32, 32), save_path="fer_recovered.png"):
    """
    Convert bit stream to image and save it.

    Parameters:
        data_bits (array-like): recovered bits (0/1)
        image_shape (tuple): original image shape (H, W)
        save_path (str): output file path

    Returns:
        PIL.Image
    """

    data_bits = np.array(data_bits, dtype=np.uint8)

    assert len(data_bits) == 8192

    # Convert bits to bytes
    byte_array = np.packbits(data_bits)

    # Reshape into image
    img_array = byte_array.reshape(image_shape)

    # Create image
    img = Image.fromarray(img_array.astype(np.uint8), mode='L')

    # Save image
    img.save(save_path)

    return img



