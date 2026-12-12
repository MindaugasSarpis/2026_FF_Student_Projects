from collections import Counter

import pandas as pd

from word_lists import (
    PROCESSED_DIR,
    VALID_GUESSES_FILE,
    VALID_SOLUTIONS_FILE,
    load_word_list,
)

OUTPUT_FILE = PROCESSED_DIR / 'opening_strategy_rankings.csv'


def main():
    guesses = load_word_list(VALID_GUESSES_FILE)
    answers = load_word_list(VALID_SOLUTIONS_FILE)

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
    for guess in guesses:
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
    best_coverage_score = best_coverage['expected_distinct_letter_hits']
    best_coverage_guesses = coverage_order[
        coverage_order['expected_distinct_letter_hits'] == best_coverage_score
    ]
    best_position = position_order.iloc[0]
    print(
        f'Evaluated {len(guesses)} valid opening guesses against '
        f'{answer_count} possible solutions.'
    )
    print('\nTop 10 by average distinct letters found per solution:')
    print(coverage_order.head(10)[[
        'guess', 'unique_letters', 'answers_covered', 'expected_distinct_letter_hits',
    ]].to_string(index=False, formatters={
        'expected_distinct_letter_hits': '{:.3f}'.format,
    }))
    print('\nTop 10 by average exact-position matches per solution:')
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
        f'Best valid guess for position matches: {best_position["guess"]} '
        f'({best_position["expected_position_matches"]:.3f}).'
    )
    print(
        f'Top guesses by the distinct-letter metric: '
        f'{", ".join(best_coverage_guesses["guess"].str.upper())} '
        f'({best_coverage_score:.3f} distinct letters found per solution).'
    )
    print('Secondary any-match percentage for those guesses:')
    for _, guess in best_coverage_guesses.iterrows():
        print(
            f'  {guess["guess"]}: {guess["answer_coverage_pct"]:.1f}% of solutions '
            'contain at least one guessed letter.'
        )
    print(f'\nFull rankings saved to {OUTPUT_FILE}')


if __name__ == '__main__':
    main()
