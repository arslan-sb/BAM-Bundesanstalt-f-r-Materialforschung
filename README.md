# BAM Technical Work Samples

## Overview

This repository contains a collection of technical work samples and demonstration applications developed for various positions at the Federal Institute for Materials Research and Testing (BAM), Berlin.

Each subfolder represents an application developed for a specific position, showcasing expertise in software engineering, signal processing, system design, and high-performance computing.

---

## Repository Structure

```
BAM-Bundesanstalt-f-r-Materialforschung/
├── README.md                                          # This file
├── .gitignore                                         # Git ignore rules
└── Student-Assistant-Fiber-Optics-ID-68-26/          # Position-specific application
    ├── README.md                                      # Application documentation
    ├── fibersense_viewer.py                           # Main application
    └── customers-100.csv                              # Sample dataset
```

### Folder Naming Convention

Each subfolder follows the pattern:  
`[Position-Title]-ID-[Job-ID]/`

This makes it easy to identify which BAM position and job ID each application addresses.

---

## Current Applications

### 1. FiberSense Signal Viewer
**Position**: Student Assistant - Fiber Optic Sensor Technology (ID: 68/26-8.6)  
**Location**: `Student-Assistant-Fiber-Optics-ID-68-26/`

A desktop application for real-time inspection and processing of fiber optic sensor data. Features include:
- PyQt6-based GUI for intuitive signal visualization
- Zero-phase Butterworth filtering (low-pass, high-pass, band-pass)
- GPU-accelerated FFT computation with graceful CPU fallback
- Export functionality for publication-ready plots

**Quick Start**:
```bash
cd Student-Assistant-Fiber-Optics-ID-68-26/
pip install PyQt6 pyqtgraph numpy scipy
python fibersense_viewer.py
```

See the [application README](./Student-Assistant-Fiber-Optics-ID-68-26/README.md) for detailed documentation.

---

## Installation & Setup

### General Requirements

- Python 3.8 or higher
- pip package manager
- Git (for cloning the repository)

### Cloning the Repository

```bash
git clone https://github.com/[your-username]/BAM-Bundesanstalt-f-r-Materialforschung.git
cd BAM-Bundesanstalt-f-r-Materialforschung
```

### Per-Application Setup

Each subfolder contains its own `README.md` with specific installation and usage instructions. Navigate to the desired application folder and follow the setup guide.

---

## Author

**Muhammad Arslan Shaukat**

- M.Sc. Computer Science (in progress), Technische Universität Dresden
- **Research Focus**: High-performance software engineering, system architecture, machine learning
- **Technical Expertise**: Python, C++, GPU computing (CUDA), distributed systems, signal processing

---

## Purpose & Philosophy

This repository serves as a comprehensive portfolio demonstrating:

1. **Software Engineering Excellence**: Clean, maintainable, well-documented code
2. **Domain Knowledge**: Understanding of signal processing, material science, and engineering challenges
3. **Performance Optimization**: GPU acceleration, algorithmic efficiency, and scalable design
4. **User Experience**: Professional GUI design and intuitive interfaces for domain experts
5. **Scientific Rigor**: Proper error handling, validation, and robustness

Each application is developed with the mindset of a researcher or engineer at BAM, prioritizing both correctness and practical utility.

---

## How to Navigate This Repository

1. **Browse Applications**: Each subfolder represents a complete, self-contained application
2. **Read Application READMEs**: Navigate to individual `README.md` files for detailed documentation, usage instructions, and technical details
3. **Run Applications**: Follow the setup instructions in each application's README
4. **Review Code**: Examine `*.py` files to understand implementation details and code quality
5. **Test with Datasets**: Use provided sample data or external datasets to evaluate functionality

---

## Contact & Inquiries

For questions regarding specific applications or positions, please refer to the respective application's documentation or contact BAM directly with the job ID referenced in the subfolder name.

---

## License

These work samples are provided as-is for evaluation purposes in the context of BAM recruitment. Each application may contain its own specific licensing information—refer to individual application folders for details.

---

## Changelog

- **May 2026**: Initial repository setup with FiberSense Signal Viewer application (ID: 68/26-8.6)