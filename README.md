# SeamlessCollage 🌌

A powerful Python tool to generate massive, seamless image collages. It features an adaptive edge-smearing algorithm, solid cores, and prevents the "Voronoi" fringing effect during alpha compositing.

## 🚀 Features

* **Zero Edge Bleed:** Custom adaptive smear algorithm ensures flawless blending without global ghosting.
* **Safe Alpha Compositing:** Handles negative and out-of-bounds offsets safely, preventing dark seam artifacts.
* **Aspect Ratio Independent:** Stretching and smearing logic intelligently adapts to the image's original shape.
* **Autosave / Progress Tracking:** Capable of handling massive resolutions (e.g., `10000x10000`), generating preview steps along the way.
* **Custom Background Support:** Automatically fills empty space with an intelligent blur-wash, or use your own `base.jpg`.

## 📦 Installation

1. Clone this repository:
   ```bash
   git clone [https://github.com/yourusername/SeamlessCollage.git](https://github.com/yourusername/SeamlessCollage.git)
   cd SeamlessCollage
   ```

2. Install the required dependencies (Pillow):
   ```bash
   pip install -r requirements.txt
   ```

## 🛠️ Usage

1. Create a folder named `assets/` and place your `.png` or `.jpg` images inside.
2. (Optional) Place a `base.jpg` in the root directory to use as a custom background canvas.
3. Open `main.py` and adjust the `my_images` configuration list at the bottom of the script:

   ```python
   my_images = [
       {"path": "assets/text_1.png", "scale_range": (0.2, 1), "smear_power": 0.7}, 
       {"path": "assets/text_2.png", "scale_range": (0.5, 2), "smear_power": 0.3}, 
   ]
   ```
   *💡 **Smear Power cheat sheet:** `0.1` = subtle edge blend, `0.3` = standard fade, `0.6+` = heavy edge fade.*

4. Run the script:
   ```bash
   python main.py
   ```

## ⚙️ Configuration Details
Inside `main.py`, under the `__main__` block, you can easily tweak:
* `OUTPUT_SIZE`: Resolution of your final output (default is `10000x10000`).
* `NUM_IMAGES`: How many random placements to generate.
* `OUTPUT_FILENAME`: Name of the final saved image.

## 📄 License
MIT License