from pydub import AudioSegment
from pydub.generators import Sine
import os

# Create a soothing Cmaj7 chord drone
freqs = [261.63, 329.63, 392.00, 493.88] # C4, E4, G4, B4
base = Sine(freqs[0]).to_audio_segment(duration=10000).apply_gain(-20)
for f in freqs[1:]:
    base = base.overlay(Sine(f).to_audio_segment(duration=10000).apply_gain(-20))

# Make it ambient by adding a fade in and fade out
base = base.fade_in(2000).fade_out(2000)

os.makedirs("backend", exist_ok=True)
base.export("backend/ambient.mp3", format="mp3")
print("Generated backend/ambient.mp3")
