# CS566 Homework 2: Line Detection using Hough Transform

## Project Overview
This project implements a vision system to detect lines and line segments in images using the Hough Transform. The system is designed to address "Challenge 1: LineFinder (15 points)" where the task is to develop a vision system that recognizes lines in an image using the Hough Transform. We will call it the line finder. The system should be tested on three images: `hough_1.png`, `hough_2.png`, and `hough_3.png`.

## Implemented Features

### 1. Edge Detection
**File**: `runHw2.py` (Canny Edge Detector parameters are set here)

**Details**:
- Edge detection is performed using `scikit-image`'s `canny` function.
- **Parameters**: `sigma=1.5`, `low_threshold=0.15`, `high_threshold=0.3` (These parameters have been adjusted for cleaner, more certain edges, reducing noise and fine textures.)
- **Rationale**: These parameters are adjusted to produce cleaner and more distinct edges, focusing on prominent structural boundaries rather than fine details or noise.

### 2. Hough Transform
**File**: `generateHoughAccumulator.py`

**Voting Scheme and Rationale**:
- **Line Equation**: The polar coordinate representation `x*sin(θ) - y*cos(θ) + ρ = 0` is used.
- **Rationale**: The standard `y = mx + c` equation is not suitable for Hough Transform due to its infinite slope range, which would require an impractically large accumulator array. The polar coordinate representation restricts `θ` to `0~π` and `ρ` to `-√(H²+W²)~√(H²+W²)`, making it more efficient.

**Implementation Details**:
- For each edge pixel, `ρ` is calculated for all possible `θ` values (from `0` to `π`).
- The calculated `(ρ, θ)` pairs cast votes into the corresponding bins of the Hough accumulator.
- The accumulator image is normalized to the `0-255` range after all votes are cast.

**Parameter Selection**:
- **Number of θ bins**: 180 (providing 1-degree resolution for `θ` from `0` to `π`).
- **Number of ρ bins**: 200.
- This resolution choice balances detection accuracy with computational efficiency.

**Functions Not Allowed**: `hough_lines()`, `hough_line_peaks()`, or any other package function that essentially performs this task.

### 3. Peak Finding
**File**: `lineFinder.py`

**Peak Finding Method**:
- **Adaptive Thresholding**: A stricter adaptive threshold is applied, typically set to the top 5% of votes in the Hough accumulator, to identify only the strongest peaks.
- **Rationale**: Adaptive thresholding is robust to varying image characteristics and edge densities, ensuring that only the most prominent lines are detected. This helps in filtering out weaker, less significant lines.
- **Line Count Limit**: The algorithm sorts peaks by vote count and selects only the top 5 strongest lines to prevent an excessive number of detections.

**Drawing Detected Lines**:
- Detected lines are drawn on a copy of the original image using the `Matplotlib Axes.plot()` function.
- All detected lines are rendered in **red** for consistency and clarity, matching the desired output style.
- The line equation `x*sin(θ) - y*cos(θ) + ρ = 0` is used to calculate points for the line, and only points within the image boundaries are drawn.
- **Restriction**: The `houghpeaks` function is **not allowed**.

### 4. Line Segment Detection
**File**: `lineSegmentFinder.py`

**Algorithm for Pruning Lines to Line Segments**:
This algorithm addresses the challenge that the standard line detection implementation does not detect the end-points of line segments in the image. It implements an algorithm that prunes the detected lines so that they correspond to the line segments from the original image (i.e., not infinite).

1. **Edge Pixel Extraction**: Canny edge detection is re-applied to the original image (converted to grayscale if it's an RGB image) to obtain precise edge pixels.
2. **Proximity Filtering**: For each detected Hough line, edge pixels that are within a specified `line_threshold` (currently 2 pixels) distance from the line are identified.
3. **Minimum Pixel Count**: Lines with fewer than a minimum number of close edge pixels (currently 5 pixels) are discarded to filter out spurious detections.
4. **Bounding Box Approach**: A simplified bounding box approach is used. The minimum and maximum coordinates of the filtered edge pixels define the extent of the line segment.
5. **Margin Application**: A small margin (5 pixels) is added to the start and end points of the segment to ensure it appears naturally without being cut too short.
6. **Coordinate Conversion**: The segment endpoints are converted back into image coordinates to define the precise start and end points of the line segment.
7. **Visualization**: The resulting line segments are drawn in **red** on the original image.

**Thresholding Note**:
- If a non-standard threshold method is used (e.g., adaptive thresholding as implemented), `hough_threshold` can be assigned a value of zero.

**Restrictions**:
- Functions such as `hough_lines()`, `hough_line_peaks()`, or any other package function that essentially performs this task are **not allowed**.

## Usage
To run the line finder and test it on the specified images (`hough_1.png`, `hough_2.png`, and `hough_3.png`), execute the `runHw2.py` script with the appropriate challenge arguments.

**Example Commands**:
- `python runHw2.py challenge1a` (Performs Edge Detection and saves the edge images.)
- `python runHw2.py challenge1b` (Generates and saves the Hough Accumulator images.)
- `python runHw2.py challenge1c` (Detects and saves infinite lines using `lineFinder.py`.)
- `python runHw2.py challenge1d` (Detects and saves finite line segments using `lineSegmentFinder.py`.)
- `python runHw2.py all` (Executes all registered functions.)

## Test Images
The system has been tested on the following images:
- `hough_1.png`, `hough_2.png`, `hough_3.png` (main test images)
- Each stage produces intermediate results with prefixes: `edge_`, `accumulator_`, `line_`, `linedetected_`