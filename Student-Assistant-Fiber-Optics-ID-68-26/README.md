# FiberSense Signal Viewer

## Overview

**FiberSense Signal Viewer** is a desktop application designed for the inspection and real-time processing of data from fiber optic sensor systems. This work sample demonstrates expertise in modern GUI design, signal processing, and high-performance computing through seamless GPU/CPU acceleration.

The application was developed as a technical work sample for the **Student Assistant - Fiber Optic Sensor Technology** position (Job ID: 68/26-8.6) at the Federal Institute for Materials Research and Testing (BAM), Division 8.6, Berlin.

### Purpose

This application enables researchers and engineers to:
- Load and visualize time-domain signals from fiber optic sensors
- Apply zero-phase Butterworth filters with configurable cutoff frequencies
- Analyze frequency spectra via FFT computation
- Leverage GPU acceleration for computationally intensive operations when available
- Export publication-ready plots in PNG format

---

## Key Features

- **Modern GUI Design**: Built with PyQt6 to provide an intuitive, responsive interface for signal analysis
- **High-Performance Plotting**: Real-time rendering of time-domain and frequency-domain data using `pyqtgraph` for optimal responsiveness
- **Robust Signal Processing**: Implementation of zero-phase Butterworth filters supporting low-pass, high-pass, and band-pass configurations via `scipy.signal`
- **GPU/CPU Adaptive Architecture**: 
  - Automatic NVIDIA GPU detection at startup
  - GPU-accelerated FFT and filtering via `CuPy` when available
  - Graceful fallback to CPU-based computation (`NumPy`/`SciPy`) for maximum compatibility
- **Flexible CSV Import**: Handles fiber optic sensor data with robust parsing and error reporting
- **Export Functionality**: Save high-quality PNG images of analysis results for documentation and publications

---

## Installation & Setup

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Core Dependencies

Install the essential packages required for the application:

```bash
pip install PyQt6 pyqtgraph numpy scipy
```

### Optional GPU Acceleration

For GPU-accelerated computation on NVIDIA GPUs, install CuPy matching your CUDA version:

```bash
# For CUDA 12.x
pip install cupy-cuda12x

# For CUDA 11.x
pip install cupy-cuda11x
```

To verify GPU availability, the application will display your compute backend on startup (either "GPU (CuPy)" or "CPU (NumPy/SciPy)").

### Running the Application

Navigate to the project directory and execute:

```bash
python fibersense_viewer.py
```

The GUI window will open, ready for data analysis.

---

## Usage

### Loading Data

1. Click the **"Load CSV…"** button
2. Select a CSV file containing fiber optic sensor measurements
3. The file must contain numeric data with at least two columns:
   - **Column 1**: Time values (seconds or indices)
   - **Column 2**: Amplitude values (sensor readings)

Example CSV format:
```
0.0,0.001
0.01,0.002
0.02,-0.001
0.03,0.0015
```

### Applying Filters

1. Choose a filter type from the **"Filter"** dropdown:
   - **Low-pass**: Attenuate high frequencies
   - **High-pass**: Attenuate low frequencies
   - **Band-pass**: Isolate a specific frequency range
2. Set cutoff frequencies using the **"Low cutoff"** and **"High cutoff"** spinboxes (in Hz)
3. Click **"Apply"** to process the signal
4. The filtered signal is displayed in blue; the raw signal remains visible in gray for comparison

### Analyzing Frequency Content

The **Spectrum** panel automatically displays the single-sided amplitude spectrum (magnitude vs. frequency) via FFT computation, updated whenever you apply a new filter.

### Exporting Results

Click **"Export PNG…"** to save the time-domain plot (raw + filtered signals) as a high-resolution PNG file for use in reports, presentations, or publications.

### GPU Acceleration

Check the **"Use GPU"** checkbox to enable GPU-accelerated computation when available. The status bar indicates which backend is active.

---

## Technical Details

### Signal Processing Pipeline

- **FFT**: Computes the single-sided amplitude spectrum using `np.fft.rfft()` or `cp.fft.rfft()` (GPU)
- **Filtering**: Designs 4th-order Butterworth filters via `scipy.signal.butter()` and applies zero-phase filtering with `scipy.signal.sosfiltfilt()`
- **Normalization**: Spectrum magnitude is normalized by the signal length for accurate representation

### Architecture

The application employs a modular design with clear separation of concerns:
- **Signal Module**: Core data structures and processing functions
- **GUI Module**: PyQt6-based user interface
- **GPU Backend**: Transparent abstraction layer for compute operations

---

## Data Source

Test datasets for fiber optic fault detection can be obtained from:  
[Kaggle - Optical Fibre Fault Detection Dataset](https://www.kaggle.com/datasets/yogi2727/optical-fibre-fault-detection)

---

## Author

**Muhammad Arslan Shaukat**

M.Sc. Computer Science (in progress)  
Technische Universität Dresden

**Research Interests**: High-performance software engineering, system architecture, and machine learning applications in signal processing.

This work sample reflects a commitment to writing clean, efficient, and maintainable code with a focus on practical utility in scientific and industrial applications.

---

## License

This work sample is provided as-is for evaluation purposes related to the BAM Student Assistant position.
