# See & Spray Prescription Generator

A Python pipeline that converts simulated weed detection model outputs into variable-rate spray prescriptions — the exact data flow between John Deere's ML team and field sprayer operations.

## What It Does

Takes a 2D weed density heatmap (simulating a computer vision model's output) and converts it into a GeoTIFF spray prescription with three application zones:

| Zone | Density Threshold | Spray Rate |
|------|-------------------|------------|
| Clean | < 0.25 | 0% |
| Light pressure | 0.25 – 0.60 | 50% |
| Heavy pressure | > 0.60 | 100% |

The output GeoTIFF is georeferenced to real GPS coordinates and can be loaded directly into QGIS or John Deere Operations Center.

## Output

![See & Spray Prescription Output](output/prescription_visualization.png)

## Chemical Savings

Variable-rate application reduces chemical usage by ~39% compared to uniform spraying across the entire field — targeting only zones with confirmed weed pressure.

## Tech Stack

- **NumPy** — simulates weed density heatmap (ML model output)
- **Rasterio** — writes georeferenced GeoTIFF (industry standard for field controllers)
- **GeoPandas + Shapely** — coordinate system and geometry handling
- **Matplotlib** — before/after visualization

## How to Run

```bash
# Clone the repo
git clone https://github.com/Bound2Skool18/see-and-spray.git
cd see-and-spray

# Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the pipeline
python3 generate_prescription.py
```

Output files will appear in the `output/` folder:
- `spray_prescription.tif` — georeferenced GeoTIFF
- `prescription_visualization.png` — before/after chart

## Why This Matters

This project mirrors the real data pipeline at John Deere between ML model outputs and field actuator control systems. The GeoTIFF format is the production-standard interchange format used by John Deere Operations Center for variable-rate application (VRA) prescriptions.
