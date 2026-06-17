import numpy as np 
import rasterio 
from rasterio.transform import from_bounds 
from rasterio.crs import CRS 
import geopandas as gpd 
from shapely.geometry import box 
import matplotlib.pyplot as plt 
import matplotlib.patches as mpatches
import os 

#Step 1: Simulate weed detection model output 

np.random.seed(42)
GRID_ROWS = 100
GRID_COLS = 100

#Weed density: 0.0 (no weeds) to 1.0 (very dense weeds)
weed_density = np.random.rand(GRID_ROWS, GRID_COLS)

# Inject a realistic "heavy pressure" patch in the middle of the field
weed_density[35:65, 35:65] = np.random.uniform(0.7, 1.0, (30, 30))


#Step 2: Convert density to spray prescription
def density_to_prescription(density_map):
    """
    Converts a weed density map into spray rate zones:
      0%  → clean zone  (density < 0.25)
     50%  → light spray (density 0.25–0.60)
    100%  → full spray  (density > 0.60)
    """

    prescription = np.zeros_like(density_map, dtype=np.float32)
    prescription[density_map >= 0.25] = 50.0
    prescription[density_map >= 0.60] = 100.0
    return prescription

prescription = density_to_prescription(weed_density)

#Step 3: Use fake GPS bounding box

WEST, SOUTH, EAST, NORTH = -91.5200, 41.5400, -91.5000, 41.5550

#Step 4: Write the GeoTIFF
os.makedirs("output", exist_ok=True)
geotiff_path = "output/spray_prescription.tif"

transform = from_bounds(WEST, SOUTH, EAST, NORTH, GRID_COLS, GRID_ROWS)

with rasterio.open(
    geotiff_path,
    "w",
    driver="GTiff",
    height=GRID_ROWS, 
    width=GRID_COLS, 
    count=1,
    dtype=np.float32,
    crs=CRS.from_epsg(4326),
    transform=transform,
) as dst:
    dst.write(prescription, 1)

print(f"GeoTIFF written to: {geotiff_path}")


#Step 5: Calculate chemical savings 

total_cells = GRID_ROWS * GRID_COLS
clean_cells = np.sum(prescription == 0.0)
light_cells  = np.sum(prescription == 50.0)
heavy_cells  = np.sum(prescription == 100.0)

baseline_chemical = total_cells * 100.0
actual_chemical   = (light_cells * 50.0) + (heavy_cells * 100.0)
savings_pct = (1 - actual_chemical / baseline_chemical) * 100

print(f"\n📊 Field Summary ({GRID_ROWS}x{GRID_COLS} grid = {total_cells} cells)")
print(f"   🟢 Clean zones (0%):  {clean_cells:>5} cells ({clean_cells/total_cells*100:.1f}%)")
print(f"   🟡 Light spray (50%): {light_cells:>5} cells ({light_cells/total_cells*100:.1f}%)")
print(f"   🔴 Full spray (100%): {heavy_cells:>5} cells ({heavy_cells/total_cells*100:.1f}%)")
print(f"\n💰 Chemical savings vs. uniform spray: {savings_pct:.1f}%")

# ─────────────────────────────────────────────
# STEP 6: Visualization — before/after
# ─────────────────────────────────────────────
fig, axes = plt.subplots(1, 3, figsize=(16, 5))
fig.suptitle("See & Spray Prescription Generator", fontsize=14, fontweight="bold")

# Panel 1: Raw weed density heatmap
im1 = axes[0].imshow(weed_density, cmap="YlOrRd", vmin=0, vmax=1)
axes[0].set_title("Weed Detection Model Output\n(Density: 0.0 – 1.0)")
plt.colorbar(im1, ax=axes[0], fraction=0.046, pad=0.04)
axes[0].set_xlabel("Column (East →)")
axes[0].set_ylabel("Row (North ↓)")

# Panel 2: Spray prescription map
cmap_zones = plt.colormaps["RdYlGn_r"].resampled(3)
im2 = axes[1].imshow(prescription, cmap=cmap_zones, vmin=0, vmax=100)
axes[1].set_title("Variable-Rate Spray Prescription\n(0% / 50% / 100%)")
patch0   = mpatches.Patch(color=cmap_zones(0.0), label="0% — Clean")
patch50  = mpatches.Patch(color=cmap_zones(0.5), label="50% — Light")
patch100 = mpatches.Patch(color=cmap_zones(1.0), label="100% — Heavy")
axes[1].legend(handles=[patch0, patch50, patch100], loc="lower right", fontsize=8)
axes[1].set_xlabel("Column (East →)")

# Panel 3: Chemical savings bar chart
categories = ["Uniform\nSpray", "See & Spray\nPrescription"]
amounts = [baseline_chemical / 1e4, actual_chemical / 1e4]  # scale for readability
colors = ["#d73027", "#1a9850"]
bars = axes[2].bar(categories, amounts, color=colors, width=0.4, edgecolor="black")
axes[2].set_title(f"Chemical Usage\n({savings_pct:.1f}% savings)")
axes[2].set_ylabel("Chemical Units (×10⁴)")
axes[2].set_ylim(0, max(amounts) * 1.25)
for bar, amount in zip(bars, amounts):
    axes[2].text(
        bar.get_x() + bar.get_width() / 2,
        bar.get_height() + max(amounts) * 0.02,
        f"{amount:.2f}",
        ha="center", va="bottom", fontsize=10, fontweight="bold"
    )

plt.tight_layout()
vis_path = "output/prescription_visualization.png"
plt.savefig(vis_path, dpi=150, bbox_inches="tight")
plt.show()
print(f"✅ Visualization saved to: {vis_path}")