from config import data_dir, output_dir
import load_data
import analysis
import plots

def main():
    if not data_dir.is_dir():
        raise FileNotFoundError(f"Data directory not found: {data_dir}")
    output_dir.mkdir(parents=True, exist_ok=True)

    for file in data_dir.glob("*.csv"):
        mutcount = load_data.count_rows(file)
        print(f"{file.name}: {mutcount}")

        df = load_data.load_skempi(file)
        parsed = load_data.parse_mutations(df)
        print("Total mutation count is:", mutcount)

        plots.heatmap(analysis.substitution_table(parsed), output_dir, file)

        analysis.print_counts(parsed)

        parsed = analysis.add_ddg(parsed)
        summary = analysis.summarize_ddg(parsed)
        summary.to_csv(output_dir / "ΔΔG_substitution.csv")

        plots.affinity_histograms(parsed, output_dir)

if __name__ == "__main__":
    main()
