# DMA Controller and Burst Transfer Simulator

## Project Description

This project is a Python-based simulation of a Direct Memory Access (DMA) Controller and burst data transfer mechanism.

It demonstrates data transfer between memory locations, compares DMA and Programmed I/O (PIO) performance, and verifies evidence integrity using SHA-256 hashing.

The project also includes a Tkinter-based Graphical User Interface (GUI) that allows users to configure and run DMA transfers, monitor controller states, view transfer progress and observe simulation results.

Both console-based and GUI-based simulations are supported.

## Project Files

- `main.py` – Main DMA simulation.
- `dma_gui.py` – Tkinter-based graphical interface for the DMA simulator.
- `burst_testing.py` – Automated burst size testing.
- `check_integrity.py` – SHA-256 integrity verification.

## Project Folders

- `Diagrams` – System architecture diagram.
- `Evidence` – Original and transferred evidence files and forensic log.
- `Screenshots` – Project execution, GUI and testing screenshots.

## Technologies Used

- Python 3
- Tkinter – Graphical user interface.
- Pillow (PIL) – Displaying the architecture diagram in the GUI.
- SHA-256 Hashing – Evidence integrity verification.
- Matplotlib and Pandas – Data analysis and visualization.

## How to Run

**Console Simulation:**
```bash
python main.py
```

**Graphical Interface:**
```bash
python dma_gui.py
```

**Burst Size Testing:**
```bash
python burst_testing.py
```

**Evidence Integrity Verification:**
```bash
python check_integrity.py
```

