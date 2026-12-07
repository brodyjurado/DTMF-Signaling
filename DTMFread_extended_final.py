#Program to read in and decode DTMF sound data from a .wav file
#Original code developed by Professors John Miller and Sarah Nichols at Mt. San Antonio College
#Modified by Brody Jurado and Albert Miranda for the ENGR 285 course

from numpy import *
import matplotlib.pyplot as plt #Necessary if you want to plot the waveform (commented out lines at the end)
import wave #Necessary for reading the .wav file
import struct #Necessary for reading the .wav file

#These first few blocks read in the .wav file to an ordinary integer data list
fileName = "EncodedSound.wav"

wavefile = wave.open(fileName, 'r')

length = wavefile.getnframes()
framerate = wavefile.getframerate()
save_data = []
for i in range(0, length):
    wavedata = wavefile.readframes(1)
    data = struct.unpack("<h", wavedata)
    save_data.append(int(data[0]))
#At this point the sound data is saved in the save_data variable

low_frequencies = [697, 770, 852, 941]
high_frequencies = [1209, 1336, 1477]
decode_matrix = [[1,2,3],[4,5,6],[7,8,9],[-1,0,-1]]

def slice_data():
    i = 0
    data_list = []
    #5 ms look-ahead window
    silence_window = int(framerate * 0.005)
    while i < length:
        #Skipping silent samples
        if save_data[i] == 0:
            i += 1
        else:
            j = 0
            current_signal = []
            #Records samples up until the end of file
            while i + j < length and any(save_data[i+j : i+j+silence_window]):
                current_signal.append(save_data[i+j])
                j += 1
            data_list.append(current_signal)
            i += j + 1
    return data_list

def calculate_coefficient(dataSample, freq):
    a = 0
    b = 0
    #Normalizing the discrete Fourier sum
    N = len(dataSample)
    for i in range(len(dataSample)):
        #Compute discrete cosine/sine Fourier components at time t = i divided by the framerate
        a += (2 / N) * dataSample[i] * cos(2 * pi * freq * i / framerate)
        b += (2 / N) * dataSample[i] * sin(2 * pi * freq * i / framerate)
    return sqrt(a**2 + b**2)

def decode_freqs(low_freq, high_freq):
    return decode_matrix[low_frequencies.index(low_freq)][high_frequencies.index(high_freq)]

sliced_data = slice_data()

for signal in sliced_data:
    #Calculate Fourier coefficients for all low and high DTMF frequencies
    low_coeffs = [calculate_coefficient(signal, f) for f in low_frequencies]
    high_coeffs = [calculate_coefficient(signal, f) for f in high_frequencies]
    #Select the low and high frequencies with the largest Fourier magnitudes
    best_low = low_frequencies[low_coeffs.index(max(low_coeffs))]
    best_high = high_frequencies[high_coeffs.index(max(high_coeffs))]
    print(decode_freqs(best_low, best_high))
    
#Time-domain waveform graph
plt.plot(range(0, length), save_data)
plt.title("Encoded DTMF Audio Waveform for Sequence [1, 1, 2, 1, 0, 1]")
plt.xlabel("Sample Index")
plt.ylabel("16-bit PCM Amplitude")

#Fourier coefficient spectrum graph
first_tone = sliced_data[0]
all_freqs = low_frequencies + high_frequencies
coeffs = [calculate_coefficient(first_tone, f) for f in all_freqs]
colors = ["tab:blue"] * 4 + ["tab:orange"] * 3

plt.figure(figsize=(8, 4))
bars = plt.bar([str(f) for f in all_freqs], coeffs, color=colors)
plt.title("Fourier Coefficient Magnitudes for First Sliced Digit ('1')")
plt.xlabel("DTMF Frequency (Hz)")
plt.ylabel("Fourier Coefficient Magnitude")
plt.ylim(0, 2400)
plt.grid(axis="y", alpha=0.3)

for bar in bars:
    yval = bar.get_height()
    plt.text(bar.get_x() + bar.get_width() / 2.0, yval + 40, f"{yval:.1f}", ha="center", fontsize=9)

plt.show()