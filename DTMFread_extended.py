#Program to read in and decode DTMF sound data from a .wav file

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
        #Compute discrete cosine/sine Fourier components at time t = i by the framerate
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
    
#plt.plot(range(0, length), save_data)
#plt.show()