from pathlib import Path

import pandas as pd


root = Path(__file__).resolve().parent.parent
processed_dir = root / 'data/processed'
processed_dir.mkdir(parents=True, exist_ok=True)

# Reading the data from the CSV file
df = pd.read_csv(root / 'data/raw/words.csv')

# Dropping empty rows, duplicates, removing empty spaces and converting to lowercase
df = df.dropna(subset=['word'])
df = df.drop_duplicates(subset=['word'])
df['word'] = df['word'].astype(str).str.strip().str.lower()


five = df[df['word'].str.fullmatch(r'[a-z]{5}')]

five.to_csv(processed_dir / 'possible_answers.csv', index=False)

letters = pd.DataFrame(
    five['word'].map(list).tolist(),
    columns=range(1, 6),
)
letters.to_csv(processed_dir / 'possible_answers_by_position.csv', index=False)

print(len(five), f'possible answers have been saved to {processed_dir / "possible_answers.csv"}')
print(f'Letter positions have been saved to {processed_dir / "possible_answers_by_position.csv"}')