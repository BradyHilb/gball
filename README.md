# GBA5 Underwater Acoustic Propagation Tool

A PyQt6-based GUI application for underwater acoustic simulation and propagation modeling.

## Features

- **Scenario Management**: Configure and save simulation scenarios
- **Vessel Configuration**: Define vessel parameters and routes
- **Environment Setup**: Configure environmental parameters for acoustic propagation
- **Simulation Engine**: Run acoustic propagation simulations using Lloyd's Mirror model
- **Results Visualization**: View and analyze simulation results

## Requirements

- Python 3.9+
- PyQt6
- NumPy
- Matplotlib

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/GBA-GUI.git
   cd GBA-GUI
   ```

2. Create and activate a virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

Run the application:
```bash
python main.py
```

Or use the provided shell script:
```bash
./run.sh
```

## Project Structure

```
├── main.py                 # Application entry point
├── requirements.txt        # Python dependencies
├── run.sh                  # Shell script to run the app
└── src/
    ├── gui/
    │   ├── main_window.py  # Main application window
    │   └── tabs/           # Tab components
    │       ├── environment_tab.py
    │       ├── results_tab.py
    │       ├── scenario_tab.py
    │       ├── simulation_tab.py
    │       └── vessel_tab.py
    ├── models/
    │   └── lloyds_mirror.py  # Acoustic propagation model
    └── utils/
        └── scenario_config.py  # Configuration utilities
```

## License

[Add your license here]
