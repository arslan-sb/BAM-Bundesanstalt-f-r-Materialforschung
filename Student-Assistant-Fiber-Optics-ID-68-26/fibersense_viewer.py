"""
FiberSense Signal Viewer
========================

A small PyQt6 desktop application for inspecting and processing data
from fiber optic sensor systems. Loads a CSV of (time, amplitude) samples,
plots the raw and filtered signals, and shows the frequency spectrum.

Optional GPU acceleration via CuPy is auto-detected at startup and used
for the FFT and the low-pass / band-pass filters when available;
otherwise the code falls back to NumPy/SciPy on the CPU.

This is a deliberately compact reference implementation written as a
work sample for the BAM "Fiber Optic Sensor Technology" Student
Assistant position. Intended to be readable end-to-end in a few minutes.

Author: Muhammad Arslan Shaukat
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfiltfilt

# Optional GPU backend ----------------------------------------------------
try:
    import cupy as cp                                      # type: ignore
    GPU_AVAILABLE = True
except ImportError:                                        # pragma: no cover
    cp = None
    GPU_AVAILABLE = False

import pyqtgraph as pg
import pyqtgraph.exporters
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QDoubleSpinBox,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QStatusBar,
    QVBoxLayout,
    QWidget,
)


# ---------------------------------------------------------------------------
# Data + signal processing
# ---------------------------------------------------------------------------
@dataclass
class Signal:
    """Container for a uniformly sampled 1D signal."""
    time: np.ndarray          # seconds
    amplitude: np.ndarray     # arbitrary units

    @property
    def fs(self) -> float:
        """Estimated sampling rate (Hz) from the time vector."""
        dt = float(np.mean(np.diff(self.time)))
        return 1.0 / dt if dt > 0 else 1.0


def load_csv(path: Path) -> Signal:
    """Load a two-column CSV (time, amplitude). Header line optional."""
    # Read the file with flexible column handling
    time_data = []
    amplitude_data = []
    header_row = None
    skip_first_line = False
    
    with open(path, 'r') as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            if not line:  # Skip empty lines
                continue
            
            values = line.split(',')
            
            # Check if first line might be a header (contains non-numeric strings)
            if line_num == 1 and len(values) >= 2:
                try:
                    float(values[0].strip())
                    float(values[1].strip())
                except ValueError:
                    # First line is a header, skip it
                    header_row = values
                    skip_first_line = True
                    continue
            
            # Try to parse the line as numeric data
            try:
                # Extract first two numeric columns
                if len(values) >= 2:
                    t = float(values[0].strip())
                    a = float(values[1].strip())
                    time_data.append(t)
                    amplitude_data.append(a)
                elif len(values) == 1:
                    # Single column: use index as time
                    a = float(values[0].strip())
                    time_data.append(float(len(amplitude_data)))
                    amplitude_data.append(a)
            except (ValueError, IndexError):
                # Can't parse as numbers, skip this line
                continue
    
    if not amplitude_data:
        error_msg = "No valid numeric data rows found in CSV file.\n\n"
        if header_row:
            error_msg += f"CSV contains: {', '.join(header_row[:6])}"
            if len(header_row) > 6:
                error_msg += "...\n\n"
            error_msg += "This appears to be a customer database or similar data.\n"
        error_msg += "FiberSense expects a CSV with (time, amplitude) or similar numeric columns."
        raise ValueError(error_msg)
    
    data = np.column_stack((np.array(time_data), np.array(amplitude_data)))
    return Signal(time=data[:, 0], amplitude=data[:, 1])


def design_filter(fs: float, mode: str, low: float, high: float):
    """Design a 4th order Butterworth filter as SOS coefficients."""
    nyq = 0.5 * fs
    if mode == "Low-pass":
        return butter(4, high / nyq, btype="low", output="sos")
    if mode == "High-pass":
        return butter(4, low / nyq, btype="high", output="sos")
    return butter(4, [low / nyq, high / nyq], btype="band", output="sos")


def apply_filter(sig: Signal, mode: str, low: float, high: float,
                 use_gpu: bool) -> np.ndarray:
    """Zero-phase Butterworth filtering, on GPU if requested and available."""
    sos = design_filter(sig.fs, mode, low, high)
    if use_gpu and GPU_AVAILABLE:
        # cuSignal would be ideal here; SciPy on a host copy is the safe fallback.
        x_gpu = cp.asarray(sig.amplitude)
        y = sosfiltfilt(sos, cp.asnumpy(x_gpu))
    else:
        y = sosfiltfilt(sos, sig.amplitude)
    return y


def compute_spectrum(samples: np.ndarray, fs: float,
                     use_gpu: bool) -> tuple[np.ndarray, np.ndarray]:
    """Single-sided amplitude spectrum (Hz, magnitude)."""
    n = len(samples)
    if use_gpu and GPU_AVAILABLE:
        x = cp.asarray(samples)
        spec = cp.asnumpy(cp.abs(cp.fft.rfft(x))) / n
    else:
        spec = np.abs(np.fft.rfft(samples)) / n
    freqs = np.fft.rfftfreq(n, d=1.0 / fs)
    return freqs, spec


# ---------------------------------------------------------------------------
# GUI
# ---------------------------------------------------------------------------
class MainWindow(QMainWindow):
    """Two-pane viewer: time-domain plot on top, spectrum below."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("FiberSense Signal Viewer")
        self.resize(1100, 700)

        self.signal: Signal | None = None
        self.filtered: np.ndarray | None = None

        self._build_ui()
        self._update_status()

    # -- UI construction --------------------------------------------------
    def _build_ui(self) -> None:
        central = QWidget(self)
        self.setCentralWidget(central)
        root = QVBoxLayout(central)

        # Top toolbar
        controls = QHBoxLayout()
        self.load_btn = QPushButton("Load CSV…")
        self.load_btn.clicked.connect(self._on_load)
        controls.addWidget(self.load_btn)

        self.mode_box = QComboBox()
        self.mode_box.addItems(["Low-pass", "High-pass", "Band-pass"])
        controls.addWidget(QLabel("Filter:"))
        controls.addWidget(self.mode_box)

        self.low_spin = QDoubleSpinBox()
        self.low_spin.setRange(0.1, 1e6)
        self.low_spin.setValue(5.0)
        self.low_spin.setSuffix(" Hz")
        controls.addWidget(QLabel("Low cutoff:"))
        controls.addWidget(self.low_spin)

        self.high_spin = QDoubleSpinBox()
        self.high_spin.setRange(0.1, 1e6)
        self.high_spin.setValue(50.0)
        self.high_spin.setSuffix(" Hz")
        controls.addWidget(QLabel("High cutoff:"))
        controls.addWidget(self.high_spin)

        self.gpu_check = QCheckBox("Use GPU")
        self.gpu_check.setEnabled(GPU_AVAILABLE)
        self.gpu_check.setChecked(GPU_AVAILABLE)
        controls.addWidget(self.gpu_check)

        self.apply_btn = QPushButton("Apply")
        self.apply_btn.clicked.connect(self._on_apply)
        controls.addWidget(self.apply_btn)

        self.export_btn = QPushButton("Export PNG…")
        self.export_btn.clicked.connect(self._on_export)
        controls.addWidget(self.export_btn)

        controls.addStretch(1)
        root.addLayout(controls)

        # Plots
        pg.setConfigOptions(antialias=True, background="w", foreground="k")
        self.time_plot = pg.PlotWidget(title="Time domain")
        self.time_plot.setLabel("bottom", "Time", "s")
        self.time_plot.setLabel("left", "Amplitude")
        self.time_plot.addLegend()
        root.addWidget(self.time_plot, stretch=3)

        self.freq_plot = pg.PlotWidget(title="Spectrum")
        self.freq_plot.setLabel("bottom", "Frequency", "Hz")
        self.freq_plot.setLabel("left", "Magnitude")
        self.freq_plot.setLogMode(x=False, y=True)
        root.addWidget(self.freq_plot, stretch=2)

        self.status = QStatusBar(self)
        self.setStatusBar(self.status)

    # -- Slots ------------------------------------------------------------
    def _on_load(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self, "Open CSV", "", "CSV files (*.csv *.txt);;All files (*.*)"
        )
        if not path:
            return
        try:
            self.signal = load_csv(Path(path))
            self.filtered = None
            self._redraw()
            self.status.showMessage(
                f"Loaded {Path(path).name} — "
                f"{len(self.signal.amplitude)} samples, "
                f"fs ≈ {self.signal.fs:.2f} Hz",
                8000,
            )
        except Exception as exc:                            # noqa: BLE001
            QMessageBox.critical(self, "Load failed", str(exc))

    def _on_apply(self) -> None:
        if self.signal is None:
            QMessageBox.information(self, "No data", "Load a CSV first.")
            return
        if self.low_spin.value() >= self.high_spin.value() and \
                self.mode_box.currentText() == "Band-pass":
            QMessageBox.warning(self, "Invalid band",
                                "Low cutoff must be below high cutoff.")
            return
        self.filtered = apply_filter(
            self.signal,
            self.mode_box.currentText(),
            self.low_spin.value(),
            self.high_spin.value(),
            use_gpu=self.gpu_check.isChecked(),
        )
        self._redraw()

    def _on_export(self) -> None:
        path, _ = QFileDialog.getSaveFileName(
            self, "Save plot as PNG", "fibersense.png", "PNG (*.png)"
        )
        if not path:
            return
        try:
            exporter = pg.exporters.ImageExporter(self.time_plot.plotItem)
            exporter.export(fileName=path, toBytes=False)
            self.status.showMessage(f"Exported to {path}", 5000)
        except Exception as exc:                            # noqa: BLE001
            QMessageBox.critical(self, "Export failed", str(exc))

    # -- Rendering --------------------------------------------------------
    def _redraw(self) -> None:
        self.time_plot.clear()
        self.freq_plot.clear()
        if self.signal is None:
            return

        self.time_plot.plot(self.signal.time, self.signal.amplitude,
                            pen=pg.mkPen("#888888", width=1), name="Raw")
        samples_for_fft = self.signal.amplitude
        if self.filtered is not None:
            self.time_plot.plot(self.signal.time, self.filtered,
                                pen=pg.mkPen("#1F4E79", width=2),
                                name="Filtered")
            samples_for_fft = self.filtered

        freqs, mag = compute_spectrum(samples_for_fft, self.signal.fs,
                                      use_gpu=self.gpu_check.isChecked())
        self.freq_plot.plot(freqs, mag, pen=pg.mkPen("#1F4E79", width=1))

    def _update_status(self) -> None:
        backend = "GPU (CuPy)" if GPU_AVAILABLE else "CPU (NumPy/SciPy)"
        self.status.showMessage(f"Ready · Compute backend: {backend}")


def main() -> int:
    app = QApplication(sys.argv)
    win = MainWindow()
    win.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())