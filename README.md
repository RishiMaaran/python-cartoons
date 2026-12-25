# python-cartoons

Two animated shorts with no image files in them. Every frame is Python drawing shapes.

| The Elevator | The Quiz Show |
| :-: | :-: |
| [![A man steps into an elevator whose buttons are ages](preview/lift.gif)](preview/lift.mp4) | [![A game show host quizzes a new graduate](preview/quiz.gif)](preview/quiz.mp4) |
| [Watch with sound, 46 s](preview/lift.mp4) | [Watch with sound, 39 s](preview/quiz.mp4) |

The people, the lighting, the film grain and the captions are all drawn with [Skia](https://github.com/skia-python/skia-python), 30 times a second. The music and sound effects are sine waves and noise from NumPy. The voices are [Kokoro](https://github.com/thewh1teagle/kokoro-onnx), a text-to-speech model that runs on a laptop.

## Render them

You need Python 3.12 and ffmpeg.

```bash
git clone https://github.com/RishiMaaran/python-cartoons && cd python-cartoons
pip install skia-python numpy scipy soundfile
python render.py quiz         # the whole film, saved to out/quiz.mp4
python render.py lift 14 20   # only seconds 14 to 20
```

## Make your own banner

[![An animated banner with a supercar under an eclipse](https://raw.githubusercontent.com/RishiMaaran/RishiMaaran/main/banner.webp)](banner.py)

```bash
pip install pillow
python banner.py banner.webp YOURNAME    # about 10 letters fit
python avatar.py avatar.png ice          # or void, or gold
```

## How a film is made

1. [`voices.py`](voices.py) holds the script. It records each line and saves when every phrase starts.
2. [`dub.py`](dub.py) writes the music and effects around those times.
3. [`lift.py`](lift.py) and [`quiz.py`](quiz.py) draw the shots. A shot is a function of time, and mouths open with the loudness of the voice.
4. [`render.py`](render.py) draws frames on nine processes, adds captions and grain, and pipes them to ffmpeg.

[`ink.py`](ink.py) is the drawing kit under all of it: under 100 lines of gradients, outlines, glows and text.

To change what they say, download `kokoro-v1.0.onnx` and `voices-v1.0.bin` from the [Kokoro releases](https://github.com/thewh1teagle/kokoro-onnx/releases), edit the script in `voices.py`, then run `voices.py` and `dub.py`.

They were made for [Actually Entry-Level](https://github.com/RishiMaaran/actually-entry-level), which finds internships that take your year. The company and job ads here are made up.

Code is MIT. The fonts in `fonts/` are under the SIL Open Font License.
