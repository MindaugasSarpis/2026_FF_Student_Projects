from collections import Counter
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
PROCESSED_DIR = ROOT / 'data/processed'
ANSWERS_FILE = PROCESSED_DIR / 'possible_answers.csv'
OUTPUT_FILE = PROCESSED_DIR / 'opening_strategy_rankings.csv'


def main():
    if not ANSWERS_FILE.is_file():
        raise FileNotFoundError(f'Candidate list not found: {ANSWERS_FILE}. Run scripts/sort.py first.')

    answer_frame = pd.read_csv(ANSWERS_FILE)
    if 'word' not in answer_frame.columns:
        raise ValueError(f'{ANSWERS_FILE} must contain a "word" column')

    answers = answer_frame['word'].dropna().astype(str).tolist()
    if not answers:
        raise ValueError(f'No candidate words found in {ANSWERS_FILE}')
    if any(len(word) != 5 or not word.isalpha() or not word.islower() for word in answers):
        raise ValueError('Candidate words must contain exactly five lowercase letters')
    if len(set(answers)) != len(answers):
        raise ValueError('Candidate word list must not contain duplicates')

    answer_letter_sets = [set(word) for word in answers]
    answer_count = len(answers)
    positional_counts = [Counter(word[position] for word in answers) for position in range(5)]
    independent_best_letters = [
        min(counts, key=lambda letter: (-counts[letter], letter))
        for counts in positional_counts
    ]
    independent_best_word = ''.join(independent_best_letters)
    independent_best_score = sum(
        counts[letter] / answer_count
        for counts, letter in zip(positional_counts, independent_best_letters)
    )

    rows = []
    for guess in answers:
        guess_letters = set(guess)
        covered_answers = sum(bool(guess_letters & letters) for letters in answer_letter_sets)
        expected_distinct_hits = sum(
            len(guess_letters & letters) for letters in answer_letter_sets
        ) / answer_count
        expected_position_matches = sum(
            guess[position] == answer[position]
            for answer in answers
            for position in range(5)
        ) / answer_count
        rows.append({
            'guess': guess,
            'unique_letters': len(guess_letters),
            'answers_covered': covered_answers,
            'answer_coverage_pct': covered_answers / answer_count * 100,
            'expected_distinct_letter_hits': expected_distinct_hits,
            'expected_position_matches': expected_position_matches,
        })

    rankings = pd.DataFrame(rows)
    coverage_order = rankings.sort_values(
        ['expected_distinct_letter_hits', 'answer_coverage_pct', 'unique_letters', 'guess'],
        ascending=[False, False, False, True],
    )
    position_order = rankings.sort_values(
        ['expected_position_matches', 'expected_distinct_letter_hits', 'guess'],
        ascending=[False, False, True],
    )
    coverage_order['coverage_rank'] = range(1, len(coverage_order) + 1)
    position_order['position_rank'] = range(1, len(position_order) + 1)
    rankings = coverage_order.merge(
        position_order[['guess', 'position_rank']],
        on='guess',
        validate='one_to_one',
    )
    rankings.to_csv(OUTPUT_FILE, index=False, float_format='%.4f')

    best_coverage = coverage_order.iloc[0]
    best_position = position_order.iloc[0]
    print(f'Evaluated {answer_count} possible opening guesses against {answer_count} candidate answers.')
    print('\nTop 10 for expected distinct-letter hits:')
    print(coverage_order.head(10)[[
        'guess', 'unique_letters', 'answers_covered', 'expected_distinct_letter_hits',
    ]].to_string(index=False, formatters={
        'expected_distinct_letter_hits': '{:.3f}'.format,
    }))
    print('\nTop 10 for expected position matches (green-letter matches):')
    print(position_order.head(10)[[
        'guess', 'expected_position_matches',
    ]].to_string(index=False, formatters={
        'expected_position_matches': '{:.3f}'.format,
    }))
    print(
        f'\nIndependent position-wise best: {independent_best_word} '
        f'({independent_best_score:.3f} expected position matches).'
    )
    print(
        f'Best valid candidate guess for position matches: {best_position["guess"]} '
        f'({best_position["expected_position_matches"]:.3f}).'
    )
    print(
        f'Best coverage guess: {best_coverage["guess"]} '
        f'({best_coverage["expected_distinct_letter_hits"]:.3f} distinct hits on average; '
        f'covers {best_coverage["answer_coverage_pct"]:.1f}% of candidates).'
    )
    print(f'\nFull rankings saved to {OUTPUT_FILE}')


if __name__ == '__main__':
    main()
