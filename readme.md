![](img/banner.svg)
# Handwriting Synthesis
Implementation of the handwriting synthesis experiments in the paper <a href="https://arxiv.org/abs/1308.0850">Generating Sequences with Recurrent Neural Networks</a> by Alex Graves.  The implementation closely follows the original paper, with a few slight deviations, and the generated samples are of similar quality to those presented in the paper.

Web demo is available <a href="https://seanvasquez.com/handwriting-generation/">here</a>.

## Usage
```python
lines = [
    "Now this is a story all about how",
    "My life got flipped turned upside down",
    "And I'd like to take a minute, just sit right there",
    "I'll tell you how I became the prince of a town called Bel-Air",
]
biases = [.75 for i in lines]
styles = [9 for i in lines]
stroke_colors = ['red', 'green', 'black', 'blue']
stroke_widths = [1, 2, 1, 2]

hand = Hand()
hand.write(
    filename='img/usage_demo.svg',
    lines=lines,
    biases=biases,
    styles=styles,
    stroke_colors=stroke_colors,
    stroke_widths=stroke_widths
)
```
![](img/usage_demo.svg)

## Generate paste-ready PNGs (Fedora 42 / modern Python)
This repo is written against **TensorFlow 1.x** (`tf.Session`, `tf.contrib.*`) and is not compatible with modern system Python (e.g. Python 3.13 on Fedora 42). The easiest way to run it reliably is via the provided container + CLI.

### Quickstart (Podman or Docker)
1) Build the image:

```bash
chmod +x run.sh
./run.sh build
```

2) Generate a PNG from inline text:

```bash
./run.sh handwrite --text "Hello world!" --out out.png --style 9 --bias 0.8 --dpi 300
```

If you prefer Docker instead of Podman:

```bash
ENGINE=docker ./run.sh build
ENGINE=docker ./run.sh handwrite --text "Hello world!" --out out.png --style 9 --bias 0.8 --dpi 300
```

3) Or generate from a file:

```bash
./run.sh handwrite --text-file note.txt --out note.png --style 9 --bias 0.8 --dpi 300
```

Notes:
- Each line is limited to **75 characters** by the model; the CLI will auto-wrap long lines unless you pass `--no-wrap`.
- Allowed characters are limited to the model's training alphabet (see `drawing.alphabet` in `drawing.py`).
- `--style` roughly controls "handwriting style" (0-12) via priming strokes included in `styles/`.
- Output is produced as SVG then converted to PNG using `inkscape` inside the container. Use `--keep-svg` if you want to keep the SVG too.
- On some systems, `inkscape` may print DBus warnings like “Failed to get connection”; as long as the command exits 0 and `out.png` is produced, it’s safe to ignore.

Currently, the `Hand` class must be imported from `demo.py`.  If someone would like to package this project to make it more usable, please [contribute](#contribute).

A pretrained model is included, but if you'd like to train your own, read <a href='https://github.com/sjvasquez/handwriting-synthesis/tree/master/data/raw'>these instructions</a>.

## Demonstrations
Below are a few hundred samples from the model, including some samples demonstrating the effect of priming and biasing the model.  Loosely speaking, biasing controls the neatness of the samples and priming controls the style of the samples. The code for these demonstrations can be found in `demo.py`.

### Demo #1:
The following samples were generated with a fixed style and fixed bias.

**Smash Mouth – All Star (<a href="https://www.azlyrics.com/lyrics/smashmouth/allstar.html">lyrics</a>)**
![](img/all_star.svg)

### Demo #2
The following samples were generated with varying style and fixed bias.  Each verse is generated in a different style.

**Vanessa Carlton – A Thousand Miles (<a href="https://www.azlyrics.com/lyrics/vanessacarlton/athousandmiles.html">lyrics</a>)**
![](img/downtown.svg)

### Demo #3
The following samples were generated with a fixed style and varying bias.  Each verse has a lower bias than the previous, with the last verse being unbiased.

**Leonard Cohen – Hallelujah (<a href="https://www.youtube.com/watch?v=dQw4w9WgXcQ">lyrics</a>)**
![](img/give_up.svg)

## Contribute
This project was intended to serve as a reference implementation for a research paper, but since the results are of decent quality, it may be worthwile to make the project more broadly usable.  I plan to continue focusing on the machine learning side of things.  That said, I'd welcome contributors who can:

  - Package this, and otherwise make it look more like a usable software project and less like research code.
  - Add support for more sophisticated drawing, animations, or anything else in this direction.  Currently, the project only creates some simple svg files.
