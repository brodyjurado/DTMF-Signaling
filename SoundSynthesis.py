#Program to write the sound produced by a wave on a string (written to a .wav file)

import numpy #Need to import NumPy this way because otherwise an important command gets overwritten by a different NumPy command
import wave #Necessary for writing the .wav file
import struct #Necessary for writing the .wav file

fileName = "SynthesizedSound.wav" #Output file name (must include .wav)

fundamental_frequency = 82 #The lowest frequency produced by the string
string_length = 0.7 #The length of the string
pluck_position = string_length/4 #The position along the string where it is plucked
stiffness = 0
gamma0 = 0.000001
gamma2 = 0

Fourier_terms = 30 #Number of terms to keep in the Fourier sum

sampleRate = 8000 #The sample rate (in Hz, integer number)
soundLevel = 40960 #Sound amplitude
soundLength = 3 #Duration of the sound (in s, integer number)

v = fundamental_frequency * 2 * string_length #Calculates the fundamental wave speed automatically (do not change this line)

pi = numpy.pi #So you don't have to always type out numpy.pi

def PluckedCoefficients(n): #The coefficients for a plucked string
    return soundLevel*string_length**2*numpy.sin(pluck_position*n*pi/string_length)/(pluck_position*(string_length-pluck_position)*(n*pi)**2)

def CreateDampedSineWaveData(gamma, omega, coef): #Creates the base damped cosine wave at the specified decay and frequency (in special array form, so that they can be quickly added together)
    return numpy.array([coef / omega * numpy.exp(-gamma*k/sampleRate) * numpy.sin(omega*k/sampleRate) for k in range(0, sampleRate*soundLength)]).astype(numpy.int16)

def CreateDampedCosineWaveData(gamma, omega, coef): #Creates the base damped cosine wave at the specified decay and frequency (in special array form, so that they can be quickly added together)
    return numpy.array([coef * gamma/omega*numpy.sqrt(1+(omega/gamma)**2) * numpy.exp(-gamma*k/sampleRate) * numpy.cos(omega*k/sampleRate - numpy.arctan(gamma/omega)) for k in range(0, sampleRate*soundLength)]).astype(numpy.int16)

def omegafunc(n): #A function for calculating the (complicated) angular frequencies
    return numpy.sqrt((n*pi*v/string_length)**2+stiffness*(n*pi/string_length)**4-(gamma0+gamma2*(n*pi/string_length)**2)**2)

#Store each frequency in the total sound in a list
freq_list = []
for n in range(1, Fourier_terms+1):
    freq_list.append(CreateDampedCosineWaveData(gamma0+gamma2*(n*pi/string_length)**2, omegafunc(n), PluckedCoefficients(n)))

soundData = sum(freq_list).tolist() #Construct the full sound wave

#Start to write the .wav file
wav_file = wave.open(fileName, "w")

#Parameters for the .wav file
nchannels = 1
sampwidth = 2
framerate = int(sampleRate)
nframes = (int(sampleRate*soundLength))
comptype = "NONE"
compname = "not compressed"

wav_file.setparams((nchannels, sampwidth, framerate, nframes,
    comptype, compname))

#Write the data to the file
for s in soundData:
    wav_file.writeframes(struct.pack('h', int(s)))

wav_file.close() #Finish writing the .wav file

print("Writing " + fileName + " complete!")