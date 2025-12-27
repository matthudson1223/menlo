"""
Patent Data Acquisition Pipeline - Phase 1
Methane Pyrolysis Patents from Google Patents Public Data

Author: Patent Data Pipeline
Purpose: Acquire 1,500-2,000 methane pyrolysis patents for LLM fine-tuning
"""

import os
import sys
import json
import logging
from datetime import datetime
from typing import Dict, List, Optional
from pathlib import Path

try:
    from google.cloud import bigquery
    from google.cloud import storage
    from google.auth import default
    from google.auth.transport.requests import Request
    import pandas as pd
except ImportError:
    print("ERROR: Required packages not installed.")
    print("Run: pip install google-cloud-bigquery google-cloud-storage pandas pyarrow")
    sys.exit(1)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('patent_acquisition.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class PatentDataAcquisition:
    """
    Handles methane pyrolysis patent data acquisition from BigQuery.
    """
    
    # Methane pyrolysis-specific CPC codes
   # Expanded CPC list to include Plasma, Molten Media, and Advanced Carbon
    CPC_CODES = [
        'C01B3/02',           # Hydrogen from hydrocarbons
        'C01B3/24',           # Hydrogen by thermocatalytic decomposition
        'C01B32/05',          # Carbon preparation from hydrocarbons
        'C10G9/00',           # Thermal cracking
        'C01B2203/0233',      # Methane feedstock indexing
        
        # --- Added Advanced Turquoise Hydrogen Codes ---
        'C01B2203/0861',      # Heating by plasma
        'C01B3/348',          # Decomposition in molten media (metals/salts)
        'B01J19/126',         # Microwave energy heating
        'B01J8/18',           # Fluidized-bed reactor designs
        'C01B32/162',         # Carbon Nanotubes (high-value output)
        'Y02E60/36'           # Climate Change Mitigation (Hydrogen tech)
    ]
    
    # Enhanced keywords for higher relevance and technical depth
    KEYWORDS = [
        # Direct methane pyrolysis terms
        'methane pyrolysis', 'methane decomposition', 'methane cracking',
        'methane thermolysis', 'methane splitting', 'non-oxidative decomposition',

        # Hydrogen production & Branding
        'turquoise hydrogen', 'CO2-free hydrogen', 'carbon black hydrogen',
        'hydrogen production from methane', 'hydrogen from natural gas',
        'solid carbon byproduct',

        # Carbon product & Morphology (Critical for LLM training)
        'carbon black production', 'carbon nanoparticle', 'graphitic carbon',
        'carbon nanotubes', 'CNTs', 'multi-walled carbon nanotubes',
        'graphene synthesis', 'carbon nanofiber',

        # Process & Reactor Physics
        'thermal decomposition of methane', 'thermochemical decomposition',
        'plasma methane', 'plasma torch', 'plasma arc', 'microwave plasma',
        'thermal plasma reactor', 'cold plasma', 'gliding arc',

        # Technology-specific & Chemical Signatures
        'molten metal methane', 'molten salt pyrolysis', 'bubble column reactor',
        'catalytic methane decomposition', 'CMD', 'nickel catalyst methane',
        'iron catalyst methane', 'acetylene selectivity', 'coke formation'
    ]
    
    def __init__(self, project_id: str, bucket_name: str, dataset_name: str = 'patent_data'):
        """
        Initialize the patent acquisition pipeline.
        
        Args:
            project_id: GCP project ID
            bucket_name: GCS bucket name for storing results
            dataset_name: BigQuery dataset name
        """
        self.project_id = project_id
        self.bucket_name = bucket_name
        self.dataset_name = dataset_name
        
        # Initialize clients
        try:
            # Get credentials - prefer explicit key over metadata service
            from google.oauth2 import service_account

            creds_file = os.getenv('GOOGLE_APPLICATION_CREDENTIALS')
            if creds_file and os.path.exists(creds_file):
                # Use explicit service account key file
                credentials = service_account.Credentials.from_service_account_file(
                    creds_file,
                    scopes=['https://www.googleapis.com/auth/bigquery',
                            'https://www.googleapis.com/auth/cloud-platform']
                )
            else:
                # Fall back to default credentials
                credentials, _ = default()

            self.bq_client = bigquery.Client(project=project_id, credentials=credentials)
            self.storage_client = storage.Client(project=project_id, credentials=credentials)
            logger.info(f"Initialized clients for project: {project_id}")
        except Exception as e:
            logger.error(f"Failed to initialize GCP clients: {e}")
            raise
            
        # Create output directories
        self.output_dir = Path('patent_data_output')
        self.output_dir.mkdir(exist_ok=True)
        
    def estimate_query_cost(self, query: str) -> Dict[str, float]:
        """
        Estimate the cost of running a BigQuery query.
        
        Args:
            query: SQL query string
            
        Returns:
            Dictionary with bytes processed and estimated cost
        """
        try:
            job_config = bigquery.QueryJobConfig(dry_run=True, use_query_cache=False)
            query_job = self.bq_client.query(query, job_config=job_config)
            
            bytes_processed = query_job.total_bytes_processed
            # BigQuery pricing: $5 per TB after free tier (1 TB/month)
            cost_estimate = (bytes_processed / (1024**4)) * 5.0
            
            return {
                'bytes_processed': bytes_processed,
                'gb_processed': bytes_processed / (1024**3),
                'estimated_cost_usd': cost_estimate,
                'within_free_tier': bytes_processed < (1024**4)  # 1 TB
            }
        except Exception as e:
            logger.error(f"Cost estimation failed: {e}")
            return {'error': str(e)}
    
    def build_patent_query(self, limit: int = 2000) -> str:
        """
        Build SQL query for methane pyrolysis patents.
        
        Args:
            limit: Maximum number of patents to retrieve
            
        Returns:
            SQL query string
        """
        # Convert CPC codes for SQL IN clause
        cpc_list = "', '".join(self.CPC_CODES)
        
        # Convert keywords for SQL LIKE clauses
        keyword_conditions = " OR ".join([
            f"LOWER(abstract.text) LIKE '%{kw}%' OR LOWER(title.text) LIKE '%{kw}%'"
            for kw in self.KEYWORDS
        ])
        
        query = f"""
        WITH patent_base AS (
          SELECT DISTINCT
            publication_number,
            country_code,
            application_number,
            filing_date,
            publication_date,
            grant_date,
            title_localized,
            abstract_localized,
            claims_localized,
            assignee,
            inventor,
            cpc,
            ipc,
            priority_claim
          FROM `patents-public-data.patents.publications`
          WHERE 
            -- Filter by CPC codes
            EXISTS (
              SELECT 1 FROM UNNEST(cpc) AS cpc_code
              WHERE cpc_code.code IN ('{cpc_list}')
            )
            -- Only granted patents (higher quality) + recent pending applications (2020+)
            AND (grant_date IS NOT NULL OR CAST(publication_date AS INT64) >= 20200101)
            -- Focus on US patents for consistency
            AND country_code = 'US'
            -- Recent patents (last 20 years)
            AND CAST(publication_date AS INT64) >= 20040101
        ),
        
        patent_filtered AS (
          SELECT
            pb.*,
            -- Take FIRST English title only (prevents duplicates)
            (SELECT text FROM UNNEST(pb.title_localized) WHERE language = 'en' LIMIT 1) AS title_text,
            -- Take FIRST English abstract only (prevents duplicates)
            (SELECT text FROM UNNEST(pb.abstract_localized) WHERE language = 'en' LIMIT 1) AS abstract_text,
            ROW_NUMBER() OVER (
              ORDER BY CAST(publication_date AS INT64) DESC
            ) AS row_num
          FROM patent_base pb
          WHERE
            -- Ensure has at least one English title and abstract
            EXISTS(SELECT 1 FROM UNNEST(pb.title_localized) WHERE language = 'en')
            AND EXISTS(SELECT 1 FROM UNNEST(pb.abstract_localized) WHERE language = 'en')
        )
        
        SELECT
          publication_number,
          country_code,
          application_number,
          filing_date,
          publication_date,
          grant_date,
          title_text,
          abstract_text,
          -- Extract assignee names (simplified)
          ARRAY(
            SELECT asn
            FROM UNNEST(assignee) AS asn
            LIMIT 5
          ) AS assignee_names,
          -- Extract inventor names (simplified)
          ARRAY(
            SELECT inv
            FROM UNNEST(inventor) AS inv
            LIMIT 10
          ) AS inventor_names,
          -- Extract CPC codes
          ARRAY(
            SELECT code
            FROM UNNEST(cpc)
            LIMIT 20
          ) AS cpc_codes
        FROM patent_filtered
        WHERE row_num <= {limit}
        ORDER BY CAST(publication_date AS INT64) DESC
        """
        
        return query
    
    def execute_query(self, query: str) -> pd.DataFrame:
        """
        Execute BigQuery query and return results as DataFrame.
        
        Args:
            query: SQL query string
            
        Returns:
            DataFrame with query results
        """
        try:
            logger.info("Executing BigQuery query...")
            query_job = self.bq_client.query(query)
            
            # Wait for query to complete
            results = query_job.result()
            
            # Log query statistics
            logger.info(f"Query completed:")
            logger.info(f"  - Bytes processed: {query_job.total_bytes_processed:,}")
            logger.info(f"  - Bytes billed: {query_job.total_bytes_billed:,}")
            logger.info(f"  - Slot time: {query_job.slot_millis} ms")
            
            # Convert to DataFrame
            df = results.to_dataframe()
            logger.info(f"Retrieved {len(df)} patent records")
            
            return df
            
        except Exception as e:
            logger.error(f"Query execution failed: {e}")
            raise

    def validate_no_duplicates(self, df: pd.DataFrame) -> None:
        """
        Validate that there are no duplicate patent numbers.

        Args:
            df: DataFrame with patent records

        Raises:
            ValueError: If duplicates are found
        """
        duplicate_count = df['publication_number'].duplicated().sum()
        if duplicate_count > 0:
            duplicates = df[df['publication_number'].duplicated(keep=False)]
            logger.error(f"Found {duplicate_count} duplicate patent records!")
            logger.error(f"Sample duplicates:\n{duplicates[['publication_number', 'title_text']].head(10)}")
            raise ValueError(f"Dataset contains {duplicate_count} duplicates. Fix the query.")

        logger.info(f"✓ No duplicates found - all {len(df)} patents are unique")

    def validate_dataset(self, df: pd.DataFrame) -> Dict[str, any]:
        """
        Validate the acquired patent dataset.
        
        Args:
            df: Patent DataFrame
            
        Returns:
            Dictionary with validation statistics
        """
        stats = {
            'total_patents': len(df),
            'date_range': {
                'earliest': df['filing_date'].min(),
                'latest': df['filing_date'].max()
            },
            'missing_data': {
                'title': df['title_text'].isna().sum(),
                'abstract': df['abstract_text'].isna().sum(),
                'assignee': df['assignee_names'].isna().sum()
            },
            'top_assignees': df['assignee_names'].explode().value_counts().head(10).to_dict(),
            'avg_abstract_length': df['abstract_text'].str.len().mean(),
            'unique_cpc_codes': df['cpc_codes'].explode().nunique()
        }
        
        # Quality checks
        quality_issues = []
        if stats['missing_data']['abstract'] > len(df) * 0.1:
            quality_issues.append(f"High missing abstracts: {stats['missing_data']['abstract']}")
        if stats['avg_abstract_length'] < 200:
            quality_issues.append(f"Short average abstract length: {stats['avg_abstract_length']:.0f} chars")
            
        stats['quality_issues'] = quality_issues
        stats['quality_score'] = 'PASS' if not quality_issues else 'REVIEW'
        
        return stats
    
    def save_results(self, df: pd.DataFrame, prefix: str = 'methane_pyrolysis_patents') -> Dict[str, str]:
        """
        Save results locally and to GCS.
        
        Args:
            df: Patent DataFrame
            prefix: Filename prefix
            
        Returns:
            Dictionary with file paths
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # Save locally
        local_files = {}
        
        # CSV format
        csv_path = self.output_dir / f"{prefix}_{timestamp}.csv"
        df.to_csv(csv_path, index=False)
        local_files['csv'] = str(csv_path)
        logger.info(f"Saved CSV: {csv_path}")
        
        # JSON format (for downstream processing)
        json_path = self.output_dir / f"{prefix}_{timestamp}.json"
        df.to_json(json_path, orient='records', lines=True)
        local_files['json'] = str(json_path)
        logger.info(f"Saved JSON: {json_path}")
        
        # Parquet format (efficient for large datasets)
        parquet_path = self.output_dir / f"{prefix}_{timestamp}.parquet"
        df.to_parquet(parquet_path, index=False)
        local_files['parquet'] = str(parquet_path)
        logger.info(f"Saved Parquet: {parquet_path}")
        
        # Upload to GCS
        try:
            bucket = self.storage_client.bucket(self.bucket_name)
            
            for format_type, local_path in local_files.items():
                blob_name = f"raw_data/{prefix}_{timestamp}.{format_type}"
                blob = bucket.blob(blob_name)
                blob.upload_from_filename(local_path)
                logger.info(f"Uploaded to GCS: gs://{self.bucket_name}/{blob_name}")
                
        except Exception as e:
            logger.warning(f"GCS upload failed: {e}")
            logger.info("Files saved locally only")
        
        return local_files
    
    def run_acquisition_pipeline(self, limit: int = 2000) -> Dict[str, any]:
        """
        Run the complete patent acquisition pipeline.
        
        Args:
            limit: Maximum number of patents to retrieve
            
        Returns:
            Dictionary with pipeline results and statistics
        """
        logger.info("="*60)
        logger.info("Starting Patent Data Acquisition Pipeline")
        logger.info("="*60)
        
        # Step 1: Build query
        logger.info(f"Step 1: Building query for {limit} patents")
        query = self.build_patent_query(limit=limit)
        
        # Step 2: Estimate cost
        logger.info("Step 2: Estimating query cost")
        cost_estimate = self.estimate_query_cost(query)
        logger.info(f"  Cost estimate: {cost_estimate}")
        
        if not cost_estimate.get('within_free_tier', True):
            logger.warning("Query exceeds free tier! Estimated cost: ${:.2f}".format(
                cost_estimate.get('estimated_cost_usd', 0)
            ))
            response = input("Continue? (yes/no): ")
            if response.lower() != 'yes':
                logger.info("Pipeline cancelled by user")
                return {'status': 'cancelled'}
        
        # Step 3: Execute query
        logger.info("Step 3: Executing query")
        df = self.execute_query(query)

        # Step 3.5: Validate no duplicates
        logger.info("Step 3.5: Checking for duplicate patents")
        self.validate_no_duplicates(df)

        # Step 4: Validate dataset
        logger.info("Step 4: Validating dataset quality")
        validation_stats = self.validate_dataset(df)
        logger.info(f"  Validation: {json.dumps(validation_stats, indent=2, default=str)}")
        
        # Step 5: Save results
        logger.info("Step 5: Saving results")
        file_paths = self.save_results(df)
        
        # Generate summary report
        summary = {
            'status': 'success',
            'timestamp': datetime.now().isoformat(),
            'query_stats': cost_estimate,
            'dataset_stats': validation_stats,
            'output_files': file_paths,
            'records_acquired': len(df)
        }
        
        # Save summary
        summary_path = self.output_dir / f"acquisition_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(summary_path, 'w') as f:
            json.dump(summary, f, indent=2, default=str)
        
        logger.info("="*60)
        logger.info("Pipeline completed successfully!")
        logger.info(f"Summary saved to: {summary_path}")
        logger.info("="*60)
        
        return summary


def main():
    """Main execution function."""
    
    # Get configuration from environment or prompt
    project_id = os.getenv('GCP_PROJECT_ID')
    if not project_id:
        project_id = input("Enter your GCP Project ID: ").strip()
    
    bucket_name = os.getenv('GCS_BUCKET_NAME', f"{project_id}-patent-data")
    
    try:
        # Initialize pipeline
        pipeline = PatentDataAcquisition(
            project_id=project_id,
            bucket_name=bucket_name
        )
        
        # Run acquisition
        results = pipeline.run_acquisition_pipeline(limit=2000)
        
        # Print summary
        print("\n" + "="*60)
        print("ACQUISITION SUMMARY")
        print("="*60)
        print(f"Status: {results['status']}")
        print(f"Patents acquired: {results.get('records_acquired', 0)}")
        print(f"Quality score: {results.get('dataset_stats', {}).get('quality_score', 'N/A')}")
        print("\nOutput files:")
        for format_type, path in results.get('output_files', {}).items():
            print(f"  - {format_type.upper()}: {path}")
        print("="*60)
        
    except KeyboardInterrupt:
        logger.info("\nPipeline interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Pipeline failed: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
