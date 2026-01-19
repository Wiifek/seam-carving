# Seam Carving Image Resizer

This project is an interactive **Streamlit web application** that demonstrates **seam carving**, a content-aware image resizing technique. The core algorithm models seam carving as a **shortest path problem on a Directed Acyclic Graph (DAG)**, allowing the image width to be reduced while preserving visually important regions.

---

## Demo

You can test the application here:

**Live Demo:** https://wiifek-seam-carving-app-jkq5ez.streamlit.app/

---

## Features

* Upload JPG or PNG images (portrait or landscape)
* Remove a configurable number of vertical seams
* Content-aware resizing using energy minimization
* Optional visualization of intermediate carving steps
* Side-by-side comparison of original and resized images
* Progress indicator during processing

---

## How It Works

1. **Energy Calculation**
   Each pixel is assigned an energy value using image gradients (Sobel filters in both horizontal and vertical directions).

2. **Graph Modeling**

   * Each pixel is treated as a node
   * Directed edges connect pixels from row *i-1* to row *i*
   * Edge weights correspond to pixel energy

3. **Shortest Path (DAG)**
   The minimum-energy vertical seam is computed using dynamic programming on the DAG.

4. **Seam Removal**
   The pixels belonging to the shortest path are removed, reducing the image width by one pixel.

5. **Iteration**
   The process is repeated until the desired number of pixels is removed.

---

## Project Structure

```
.
├── app.py            # Streamlit application (UI + interaction)
├── seam_carver.py    # Seam carving algorithm implementation
├── README.md         # Project documentation
```

---

## Installation

### Prerequisites

* Python 3.9+

### Install Dependencies

```bash
pip install streamlit numpy scipy imageio
```

---

## Running the App Locally

```bash
streamlit run app.py
```

Then open the provided local URL in your browser.

---

## Usage

1. Upload an image (JPG or PNG)
2. Select the number of pixels (seams) to remove from the width
3. (Optional) Enable intermediate step visualization
4. Click **Resize Image**
5. Compare the original and resized images

---

## Technical Notes

* Portrait images are automatically rotated internally to simplify vertical seam removal
* Energy computation uses convolution-based gradient magnitude
* The shortest path is computed efficiently using row-wise dynamic programming
* The algorithm removes **vertical seams only** (horizontal resizing can be added similarly)

---

## Limitations

* Processing time increases linearly with the number of seams removed
* Large images with many seams may be slow when intermediate visualization is enabled

---

## Author

Developed as a practical demonstration of graph-based optimization applied to image processing.

---

## License

This project is provided for educational purposes. You may adapt and extend it freely.
