import subprocess, sys, wave
import numpy as np
from pathlib import Path

STEMS = ["vocals", "drums", "bass", "other"]

if len(sys.argv) < 3:
    sys.exit("Usage: py split.py song.mp3 vocals bass")

song = sys.argv[1]
keep = [s for s in sys.argv[2:] if s in STEMS]
if not keep:
    sys.exit("Pick from: vocals, drums, bass, other")

subprocess.run([sys.executable, "-m", "demucs", "-o", "separated", song], check=True)

folder = Path("separated/htdemucs") / Path(song).stem
mix = None
for s in keep:
    with wave.open(str(folder / f"{s}.wav")) as w:
        params = w.getparams()
        data = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.int32)
    mix = data if mix is None else mix + data

mix = np.clip(mix, -32768, 32767).astype(np.int16)
out = f"{Path(song).stem}_{'_'.join(keep)}.wav"
with wave.open(out, "wb") as w:
    w.setparams(params)
    w.writeframes(mix.tobytes())
print("Saved", out)
