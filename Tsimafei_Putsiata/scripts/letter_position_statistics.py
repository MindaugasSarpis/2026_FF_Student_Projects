import string

import pandas as pd


letters = pd.read_csv('data/processed/possible_answers_by_position.csv')
total_words = len(letters)

if total_words == 0:
    raise ValueError('No words found in possible_answers_by_position.csv')

counts = (
    letters.melt(var_name='position', value_name='letter')
    .assign(position=lambda df: df['position'].astype(int))
    .groupby(['position', 'letter'])
    .size()
)

all_positions = pd.MultiIndex.from_product(
    [range(1, 6), list(string.ascii_lowercase)],
    names=['position', 'letter'],
)
statistics = counts.reindex(all_positions, fill_value=0).rename('count').reset_index()
statistics['percentage'] = statistics['count'] / total_words * 100
statistics = statistics.sort_values(
    ['position', 'count', 'letter'],
    ascending=[True, False, True],
)

output_file = 'data/processed/letter_position_statistics.csv'
statistics.to_csv(output_file, index=False, float_format='%.2f')

print(statistics.to_string(index=False, formatters={'percentage': '{:.2f}%'.format}))
print(f'\nLetter position statistics saved to {output_file}')
