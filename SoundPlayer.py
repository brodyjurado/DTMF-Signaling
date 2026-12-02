#A very basic program for playing a sound file

#Warning: You'll need to install the PyObjC library in addition to the PlaySound library below

from playsound import playsound #Library needed to play sound files in Python
import sys, glob, shutil, os #Libraries needed to read/write files/folders and other system operations
from pathlib import Path #Library to determine file paths automatically

filename = "SynthesizedSound.wav"

file_path = str(Path(__file__).parent.absolute()) + "/" + filename

playsound(file_path)