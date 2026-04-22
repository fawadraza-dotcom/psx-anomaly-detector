# PSX Tactical Anomaly Detector

This is a premium trading intelligence tool designed to scan Pakistan Stock Exchange (PSX) market data for unusual patterns (anomalies) that may indicate high-conviction trading opportunities.

## Features

- **Algorithmic Scoring**: Computes scores based on Volume Spikes, Price Displacement, and Range Expansion.
- **Classification Engine**: Categorizes signals into High Conviction, Watchlist, Low Score, or Ignore.
- **Premium Dashboard**: A sleek, dark-mode web interface with glassmorphism aesthetics.
- **Synthetic Data Support**: Includes a generator for testing the system without live data.

## Installation

1. **Clone/Extract** the project to your local machine.
2. **Install Dependencies**:
   ```bash
   pip install pandas numpy flask
   ```
   *Note: If you are on macOS and see an "xcode-select" error, please install the Command Line Tools by running `xcode-select --install`.*

3. **Generate Sample Data** (Optional):
   ```bash
   python3 generate_sample_data.py
   ```

## Running the Application

1. Start the Flask server:
   ```bash
   python3 app.py
   ```
2. Open your browser and navigate to `http://127.0.0.1:5001`.
3. Upload the `sample_psx_data.csv` file to see the analysis results.

## Project Structure

- `app.py`: Flask web server and routing.
- `tactical_engine.py`: Core anomaly detection mathematics.
- `generate_sample_data.py`: Utility to create test data.
- `templates/`: HTML templates for the dashboard and results.
- `static/`: CSS styling for the premium interface.
