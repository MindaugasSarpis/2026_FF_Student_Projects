from pathlib import Path
import shutil
import kagglehub

out_dir = Path("../data")
out_dir.mkdir(parents=True, exist_ok=True)

cache_dir = Path(kagglehub.dataset_download("ryanjt/us-domestic-flights-from-1990-to-2009"))
src_file = max((p for p in cache_dir.rglob("*") if p.is_file()), key=lambda p: p.stat().st_size)

dst_file = out_dir / "USA_flights_1990-2009.csv"
shutil.copy2(src_file, dst_file)
print("Saved to:", dst_file.resolve())