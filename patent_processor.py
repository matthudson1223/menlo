"""
Phase 2: Patent Processing Pipeline - Main Orchestrator

Coordinates all processing stages to transform raw patents into training data.

Pipeline Stages:
1. Load raw patent data
2. Clean text (HTML, encoding, standardization)
3. Extract technical features (temperature, catalysts)
4. Score quality (4-dimension model)
5. Filter by quality threshold
6. Deduplicate (TF-IDF similarity)
7. Format training data (Anthropic JSONL)
8. Generate summary report

Usage:
    python patent_processor.py --input <path> [options]
"""

import argparse
import json
import logging
from pathlib import Path
from datetime import datetime
from typing import Tuple
import pandas as pd

from phase2_preprocessing.text_cleaner import PatentTextCleaner
from phase2_preprocessing.technical_extractor import TechnicalFeatureExtractor
from phase2_preprocessing.quality_scorer import PatentQualityScorer
from phase2_preprocessing.deduplicator import PatentDeduplicator
from phase2_preprocessing.training_formatter import TrainingDataFormatter


class PatentProcessingPipeline:
    """
    Main pipeline orchestrator for Phase 2 patent processing.

    Transforms raw patents → high-quality training examples.
    """

    def __init__(self,
                 input_path: str,
                 output_dir: str = 'processed_data_output',
                 min_quality_score: int = 60,
                 dedup_threshold: float = 0.85):
        """
        Initialize pipeline.

        Args:
            input_path: Path to raw patent data (CSV/JSON/Parquet)
            output_dir: Output directory for processed data
            min_quality_score: Minimum quality score to keep (0-100)
            dedup_threshold: Similarity threshold for deduplication
        """
        self.input_path = Path(input_path)
        self.output_dir = Path(output_dir)
        self.min_quality_score = min_quality_score
        self.dedup_threshold = dedup_threshold

        # Create output directories
        self.intermediate_dir = self.output_dir / 'intermediate'
        self.final_dir = self.output_dir / 'final'
        self.splits_dir = self.final_dir / 'dataset_splits'
        self.reports_dir = self.output_dir / 'reports'

        for dir_path in [self.intermediate_dir, self.final_dir, self.splits_dir, self.reports_dir]:
            dir_path.mkdir(parents=True, exist_ok=True)

        # Initialize processors
        self.cleaner = PatentTextCleaner()
        self.extractor = TechnicalFeatureExtractor()
        self.scorer = PatentQualityScorer()
        self.deduplicator = PatentDeduplicator(similarity_threshold=dedup_threshold)
        self.formatter = TrainingDataFormatter()

        # Setup logging
        self.logger = logging.getLogger(__name__)

    def load_data(self) -> pd.DataFrame:
        """
        Load raw patent data.

        Returns:
            DataFrame with patent records
        """
        self.logger.info("="*80)
        self.logger.info("Stage 1: Loading raw patent data")
        self.logger.info("="*80)

        suffix = self.input_path.suffix.lower()

        if suffix == '.csv':
            df = pd.read_csv(self.input_path)
        elif suffix == '.json':
            df = pd.read_json(self.input_path, lines=True)
        elif suffix == '.parquet':
            df = pd.read_parquet(self.input_path)
        else:
            raise ValueError(f"Unsupported file format: {suffix}")

        self.logger.info(f"Loaded {len(df)} patents from {self.input_path}")
        return df

    def clean_text(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean patent text.

        Args:
            df: Raw patent DataFrame

        Returns:
            DataFrame with cleaned text
        """
        self.logger.info("\n" + "="*80)
        self.logger.info("Stage 2: Cleaning patent text")
        self.logger.info("="*80)

        df_clean = self.cleaner.clean_patents(df)

        # Save intermediate result
        output_path = self.intermediate_dir / 'cleaned_patents.parquet'
        df_clean.to_parquet(output_path, index=False)
        self.logger.info(f"Saved cleaned patents to: {output_path}")

        return df_clean

    def extract_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Extract technical features.

        Args:
            df: Cleaned patent DataFrame

        Returns:
            DataFrame with technical features
        """
        self.logger.info("\n" + "="*80)
        self.logger.info("Stage 3: Extracting technical features")
        self.logger.info("="*80)

        df_enriched = self.extractor.extract_features_batch(df)

        # Save intermediate result
        output_path = self.intermediate_dir / 'enriched_patents.parquet'
        df_enriched.to_parquet(output_path, index=False)
        self.logger.info(f"Saved enriched patents to: {output_path}")

        return df_enriched

    def score_quality(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Score patent quality.

        Args:
            df: Enriched patent DataFrame

        Returns:
            DataFrame with quality scores
        """
        self.logger.info("\n" + "="*80)
        self.logger.info("Stage 4: Scoring patent quality")
        self.logger.info("="*80)

        df_scored = self.scorer.score_patents(df)

        # Save intermediate result
        output_path = self.intermediate_dir / 'scored_patents.parquet'
        df_scored.to_parquet(output_path, index=False)
        self.logger.info(f"Saved scored patents to: {output_path}")

        return df_scored

    def filter_by_quality(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Filter patents by quality score.

        Args:
            df: Scored patent DataFrame

        Returns:
            Filtered DataFrame
        """
        self.logger.info("\n" + "="*80)
        self.logger.info(f"Stage 5: Filtering by quality (min score: {self.min_quality_score})")
        self.logger.info("="*80)

        # Extract total scores
        total_scores = df['quality_score'].apply(lambda x: x['total'])

        # Show score distribution
        import numpy as np
        self.logger.info(f"\nQuality Score Distribution:")
        self.logger.info(f"  Min: {total_scores.min():.1f}")
        self.logger.info(f"  Max: {total_scores.max():.1f}")
        self.logger.info(f"  Mean: {total_scores.mean():.1f}")
        self.logger.info(f"  Median: {total_scores.median():.1f}")
        self.logger.info(f"  Patents ≥80: {(total_scores >= 80).sum()}")
        self.logger.info(f"  Patents ≥60: {(total_scores >= 60).sum()}")
        self.logger.info(f"  Patents ≥40: {(total_scores >= 40).sum()}")
        self.logger.info(f"  Patents ≥20: {(total_scores >= 20).sum()}")

        # Filter
        df_filtered = df[total_scores >= self.min_quality_score].copy()

        if len(df_filtered) == 0:
            self.logger.warning(f"\n⚠️  NO PATENTS passed the quality threshold of {self.min_quality_score}")
            self.logger.warning(f"⚠️  Consider lowering --min-quality to 40 or 20")
            self.logger.warning(f"⚠️  Based on distribution above, try: --min-quality {int(total_scores.median())}")
        else:
            self.logger.info(f"\nKept {len(df_filtered)}/{len(df)} patents ({len(df_filtered)/len(df)*100:.1f}%)")
            self.logger.info(f"Filtered out {len(df) - len(df_filtered)} low-quality patents")

        return df_filtered

    def deduplicate(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, list]:
        """
        Remove duplicate patents.

        Args:
            df: Filtered patent DataFrame

        Returns:
            Tuple of (deduplicated_df, duplicate_pairs)
        """
        self.logger.info("\n" + "="*80)
        self.logger.info(f"Stage 6: Deduplicating (threshold: {self.dedup_threshold})")
        self.logger.info("="*80)

        df_dedup, duplicates = self.deduplicator.deduplicate(df)

        # Save deduplicated patents
        output_path = self.intermediate_dir / 'deduplicated_patents.parquet'
        df_dedup.to_parquet(output_path, index=False)
        self.logger.info(f"Saved deduplicated patents to: {output_path}")

        # Save duplicate map
        if duplicates:
            dup_map_path = self.intermediate_dir / 'duplicate_map.json'
            with open(dup_map_path, 'w') as f:
                json.dump(duplicates, f, indent=2)
            self.logger.info(f"Saved duplicate map to: {dup_map_path}")

        return df_dedup, duplicates

    def format_training_data(self, df: pd.DataFrame) -> dict:
        """
        Format training data in Anthropic JSONL format.

        Args:
            df: Deduplicated patent DataFrame

        Returns:
            Dict with formatting statistics
        """
        self.logger.info("\n" + "="*80)
        self.logger.info("Stage 7: Formatting training data (Anthropic format)")
        self.logger.info("="*80)

        stats = self.formatter.format_dataset(df, self.splits_dir)

        self.logger.info(f"Generated {stats['total_examples']} total training examples")
        self.logger.info(f"  Train: {stats['train_examples']} examples ({stats['train_patents']} patents)")
        self.logger.info(f"  Validation: {stats['val_examples']} examples ({stats['val_patents']} patents)")
        self.logger.info(f"  Test: {stats['test_examples']} examples ({stats['test_patents']} patents)")

        return stats

    def generate_summary(self,
                        initial_count: int,
                        cleaned_count: int,
                        enriched_count: int,
                        filtered_count: int,
                        dedup_count: int,
                        training_stats: dict,
                        duplicates: list) -> dict:
        """
        Generate pipeline summary report.

        Returns:
            Dict with comprehensive statistics
        """
        self.logger.info("\n" + "="*80)
        self.logger.info("Stage 8: Generating summary report")
        self.logger.info("="*80)

        summary = {
            'pipeline_info': {
                'timestamp': datetime.now().isoformat(),
                'input_file': str(self.input_path),
                'min_quality_score': self.min_quality_score,
                'dedup_threshold': self.dedup_threshold
            },
            'processing_stages': {
                'initial_patents': initial_count,
                'after_cleaning': cleaned_count,
                'after_enrichment': enriched_count,
                'after_quality_filter': filtered_count,
                'after_deduplication': dedup_count,
                'final_training_patents': training_stats['train_patents'] + training_stats['val_patents'] + training_stats['test_patents']
            },
            'training_data': training_stats,
            'deduplication': {
                'duplicates_found': len(duplicates),
                'duplicates_removed': len({dup['remove'] for dup in duplicates}),
                'threshold': self.dedup_threshold
            }
        }

        # Save summary
        summary_path = self.reports_dir / f'processing_summary_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
        with open(summary_path, 'w') as f:
            json.dump(summary, f, indent=2)

        self.logger.info(f"Saved summary report to: {summary_path}")

        return summary

    def run_pipeline(self) -> dict:
        """
        Execute complete processing pipeline.

        Returns:
            Dict with pipeline statistics
        """
        start_time = datetime.now()

        self.logger.info("\n" + "="*80)
        self.logger.info(" PHASE 2: PATENT PROCESSING PIPELINE")
        self.logger.info("="*80)
        self.logger.info(f"Started at: {start_time.strftime('%Y-%m-%d %H:%M:%S')}")

        try:
            # Stage 1: Load data
            df = self.load_data()
            initial_count = len(df)

            # Stage 2: Clean text
            df_clean = self.clean_text(df)
            cleaned_count = len(df_clean)

            # Stage 3: Extract features
            df_enriched = self.extract_features(df_clean)
            enriched_count = len(df_enriched)

            # Stage 4: Score quality
            df_scored = self.score_quality(df_enriched)

            # Stage 5: Filter by quality
            df_filtered = self.filter_by_quality(df_scored)
            filtered_count = len(df_filtered)

            # Stage 6: Deduplicate
            df_dedup, duplicates = self.deduplicate(df_filtered)
            dedup_count = len(df_dedup)

            # Stage 7: Format training data
            training_stats = self.format_training_data(df_dedup)

            # Stage 8: Generate summary
            summary = self.generate_summary(
                initial_count, cleaned_count, enriched_count,
                filtered_count, dedup_count, training_stats, duplicates
            )

            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()

            self.logger.info("\n" + "="*80)
            self.logger.info(" PIPELINE COMPLETED SUCCESSFULLY!")
            self.logger.info("="*80)
            self.logger.info(f"Duration: {duration:.1f} seconds")
            self.logger.info(f"Final training examples: {training_stats['total_examples']}")
            self.logger.info("="*80)

            return summary

        except Exception as e:
            self.logger.error(f"Pipeline failed: {e}", exc_info=True)
            raise


def main():
    """Main execution function."""
    parser = argparse.ArgumentParser(
        description='Phase 2: Patent Processing Pipeline',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Process all patents with default settings
  python patent_processor.py --input patent_data_output/methane_pyrolysis_patents_20251224_225016.json

  # Process with custom quality threshold
  python patent_processor.py --input data.json --min-quality 70

  # Process with custom deduplication threshold
  python patent_processor.py --input data.json --dedup-threshold 0.90
        """
    )

    parser.add_argument('--input', required=True,
                       help='Input patent data file (CSV, JSON, or Parquet)')
    parser.add_argument('--output', default='processed_data_output',
                       help='Output directory (default: processed_data_output)')
    parser.add_argument('--min-quality', type=int, default=60,
                       help='Minimum quality score (0-100, default: 60)')
    parser.add_argument('--dedup-threshold', type=float, default=0.85,
                       help='Deduplication similarity threshold (0-1, default: 0.85)')
    parser.add_argument('--verbose', action='store_true',
                       help='Enable verbose logging')

    args = parser.parse_args()

    # Setup logging
    log_level = logging.DEBUG if args.verbose else logging.INFO
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler('phase2_pipeline.log')
        ]
    )

    # Run pipeline
    pipeline = PatentProcessingPipeline(
        input_path=args.input,
        output_dir=args.output,
        min_quality_score=args.min_quality,
        dedup_threshold=args.dedup_threshold
    )

    summary = pipeline.run_pipeline()

    # Print summary
    print("\n" + "="*80)
    print(" PROCESSING SUMMARY")
    print("="*80)
    print(f"Input patents: {summary['processing_stages']['initial_patents']}")
    print(f"High-quality patents: {summary['processing_stages']['after_quality_filter']}")
    print(f"After deduplication: {summary['processing_stages']['after_deduplication']}")
    print(f"\nTraining Data:")
    print(f"  Total examples: {summary['training_data']['total_examples']}")
    print(f"  Train: {summary['training_data']['train_examples']}")
    print(f"  Validation: {summary['training_data']['val_examples']}")
    print(f"  Test: {summary['training_data']['test_examples']}")
    print("="*80)


if __name__ == "__main__":
    main()
