"""Export or score a local review packet for a synthetic reply study."""

import argparse
import json
from pathlib import Path

from .live_generation import load_study
from .reply_diagnostics import contrast_reviews, diagnose_reviews
from .reply_quality import compare_reviews, prepare_reviews, review_progress, summarize_reviews
from .reply_review_form import rating_template, render_review_form
from .strict_json import DuplicateJSONField, unique_object


def _load_json(path, label):
    try:
        return json.loads(path.read_text(encoding='utf-8'), object_pairs_hook=unique_object)
    except DuplicateJSONField:
        raise ValueError(f'{label} JSON has a duplicate field') from None


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('export', 'score', 'form', 'progress', 'compare', 'diagnose', 'contrast'))
    parser.add_argument('manifest', type=Path)
    parser.add_argument('study', type=Path)
    parser.add_argument('criteria', type=Path)
    parser.add_argument('--seed', type=int, required=True, help='Use the same coordinator seed for export and score')
    parser.add_argument('--ratings', type=Path, help='Ratings file for scoring, diagnostics or progress')
    parser.add_argument('--second-ratings', type=Path, help='Second completed file for compare only')
    parser.add_argument('--second-seed', type=int, help='Shuffle seed of the second review form for compare only')
    parser.add_argument('--baseline', help='Baseline condition name for contrast')
    parser.add_argument('--comparison', help='Comparison condition name for contrast')
    parser.add_argument('--output', type=Path, required=True, help='New output file (HTML for form, JSON otherwise)')
    args = parser.parse_args(argv)
    try:
        if (args.action in ('score', 'diagnose', 'contrast', 'progress', 'compare')) != (args.ratings is not None):
            raise ValueError('Provide --ratings for score, diagnose, contrast, progress or compare only')
        if (args.action == 'compare') != (args.second_ratings is not None):
            raise ValueError('Provide --second-ratings for compare only')
        if args.second_seed is not None and args.action != 'compare':
            raise ValueError('Provide --second-seed for compare only')
        condition_flags = (args.baseline is not None, args.comparison is not None)
        if condition_flags != (args.action == 'contrast',) * 2:
            raise ValueError('Provide both --baseline and --comparison for contrast only')
        inputs = load_study(args.manifest)
        study = _load_json(args.study, 'Study')
        criteria = _load_json(args.criteria, 'Criteria')
        packet, key = prepare_reviews(inputs, study, criteria, seed=args.seed)
        if args.action == 'export':
            result = dict(packet=packet, rating_template=rating_template(packet))
        elif args.action == 'form':
            result = None
        else:
            ratings = _load_json(args.ratings, 'Ratings')
            if args.action == 'compare':
                right = _load_json(args.second_ratings, 'Second ratings')
                right_packet = right_key = None
                if args.second_seed is not None:
                    right_packet, right_key = prepare_reviews(inputs, study, criteria, seed=args.second_seed)
                result = compare_reviews(packet, key, ratings, right,
                                         right_packet=right_packet, right_key=right_key)
            elif args.action == 'contrast':
                result = contrast_reviews(packet, key, ratings, baseline=args.baseline, comparison=args.comparison)
            else:
                report = {'progress': review_progress, 'score': summarize_reviews, 'diagnose': diagnose_reviews}
                result = report[args.action](packet, key, ratings)
        payload = (render_review_form(packet, key) if args.action == 'form' else
                   json.dumps(result, indent=2, allow_nan=False, ensure_ascii=False) + '\n')
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open('x', encoding='utf-8') as handle:
            handle.write(payload)
        print(args.output)
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
        parser.exit(2, f'Reply review failed: {exc}\n')


if __name__ == '__main__':
    main()
