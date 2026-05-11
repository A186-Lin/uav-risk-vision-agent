from pathlib import Path
from generate_demo_images import main as generate_images
from batch_analyzer import analyze_folder

PROJECT_ROOT = Path(__file__).resolve().parents[1]
IMG_DIR = PROJECT_ROOT / "data" / "sample_images"
OUTPUT_DIR = PROJECT_ROOT / "outputs"


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    if not any(IMG_DIR.glob("*.jpg")):
        generate_images()
    df = analyze_folder(IMG_DIR)
    out = OUTPUT_DIR / "risk_batch_results.csv"
    df.to_csv(out, index=False, encoding="utf-8-sig")
    print("Pipeline finished.")
    print(out)


if __name__ == "__main__":
    main()
