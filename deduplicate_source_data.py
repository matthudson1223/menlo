"""
Quick script to remove duplicates from existing patent data files.
This is a workaround until Phase 1 can be re-run with the fixed query.
"""

import json
import pandas as pd
from pathlib import Path
from datetime import datetime

def deduplicate_jsonl(input_file: str, output_file: str):
    """
    Remove duplicate patents from JSONL file.

    Args:
        input_file: Path to input JSONL file with duplicates
        output_file: Path to output JSONL file without duplicates
    """
    print(f"Reading {input_file}...")

    # Read all patents
    patents = []
    with open(input_file, 'r') as f:
        for line in f:
            patents.append(json.loads(line))

    print(f"Total patents read: {len(patents)}")

    # Create DataFrame to leverage pandas deduplication
    df = pd.DataFrame(patents)

    # Count duplicates
    duplicate_count = df['publication_number'].duplicated().sum()
    print(f"Duplicates found: {duplicate_count}")

    # Remove duplicates, keeping first occurrence
    df_unique = df.drop_duplicates(subset=['publication_number'], keep='first')

    print(f"Unique patents remaining: {len(df_unique)}")

    # Save deduplicated JSONL
    with open(output_file, 'w') as f:
        for _, row in df_unique.iterrows():
            f.write(json.dumps(row.to_dict()) + '\n')

    print(f"Saved deduplicated patents to: {output_file}")

    # Also save as CSV and Parquet
    csv_file = output_file.replace('.json', '.csv')
    parquet_file = output_file.replace('.json', '.parquet')

    df_unique.to_csv(csv_file, index=False)
    df_unique.to_parquet(parquet_file, index=False)

    print(f"Also saved as:")
    print(f"  CSV: {csv_file}")
    print(f"  Parquet: {parquet_file}")

    return len(patents), len(df_unique), duplicate_count

if __name__ == "__main__":
    # Process the most recent patent file
    input_file = "patent_data_output/methane_pyrolysis_patents_20251227_142039.json"

    # Create output filename with timestamp
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    output_file = f"patent_data_output/methane_pyrolysis_patents_deduped_{timestamp}.json"

    print("="*60)
    print("Patent Data Deduplication Script")
    print("="*60)

    total, unique, duplicates = deduplicate_jsonl(input_file, output_file)

    print("\n" + "="*60)
    print("Summary:")
    print(f"  Input patents: {total}")
    print(f"  Duplicates removed: {duplicates}")
    print(f"  Unique patents: {unique}")
    print(f"  Deduplication rate: {duplicates/total*100:.1f}%")
    print("="*60)
