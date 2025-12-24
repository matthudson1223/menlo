"""
Patent Data Analysis Script
Analyzes acquired methane pyrolysis patent dataset and generates insights
"""

import pandas as pd
import json
import sys
from pathlib import Path
from collections import Counter
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

try:
    import matplotlib.pyplot as plt
    import seaborn as sns
    PLOTTING_AVAILABLE = True
except ImportError:
    PLOTTING_AVAILABLE = False
    print("Note: matplotlib/seaborn not available. Plots will be skipped.")


class PatentDataAnalyzer:
    """Analyzes patent dataset and generates insights."""
    
    def __init__(self, data_path: str):
        """
        Initialize analyzer with patent data.
        
        Args:
            data_path: Path to patent CSV/JSON/Parquet file
        """
        self.data_path = Path(data_path)
        self.df = self._load_data()
        self.output_dir = Path('analysis_output')
        self.output_dir.mkdir(exist_ok=True)
        
    def _load_data(self) -> pd.DataFrame:
        """Load patent data from file."""
        suffix = self.data_path.suffix.lower()
        
        if suffix == '.csv':
            return pd.read_csv(self.data_path)
        elif suffix == '.json':
            return pd.read_json(self.data_path, lines=True)
        elif suffix == '.parquet':
            return pd.read_parquet(self.data_path)
        else:
            raise ValueError(f"Unsupported file format: {suffix}")
    
    def generate_summary_statistics(self) -> dict:
        """Generate comprehensive summary statistics."""
        
        # Basic counts
        total_patents = len(self.df)
        
        # Date analysis
        self.df['filing_year'] = pd.to_datetime(
            self.df['filing_date'], 
            format='%Y%m%d', 
            errors='coerce'
        ).dt.year
        
        self.df['grant_year'] = pd.to_datetime(
            self.df['grant_date'], 
            format='%Y%m%d', 
            errors='coerce'
        ).dt.year
        
        # Text length analysis
        self.df['abstract_length'] = self.df['abstract_text'].str.len()
        self.df['title_length'] = self.df['title_text'].str.len()
        self.df['claim_length'] = self.df['first_claim'].str.len()
        
        # Missing data
        missing_data = {
            col: self.df[col].isna().sum() 
            for col in ['abstract_text', 'title_text', 'first_claim', 'assignee_names']
        }
        
        stats = {
            'dataset_overview': {
                'total_patents': total_patents,
                'unique_publication_numbers': self.df['publication_number'].nunique(),
                'date_range': {
                    'earliest_filing': int(self.df['filing_year'].min()) if not pd.isna(self.df['filing_year'].min()) else None,
                    'latest_filing': int(self.df['filing_year'].max()) if not pd.isna(self.df['filing_year'].max()) else None,
                    'earliest_grant': int(self.df['grant_year'].min()) if not pd.isna(self.df['grant_year'].min()) else None,
                    'latest_grant': int(self.df['grant_year'].max()) if not pd.isna(self.df['grant_year'].max()) else None
                }
            },
            'data_quality': {
                'missing_abstracts': missing_data['abstract_text'],
                'missing_abstracts_pct': round(missing_data['abstract_text'] / total_patents * 100, 2),
                'missing_titles': missing_data['title_text'],
                'missing_claims': missing_data['first_claim'],
                'missing_assignees': missing_data['assignee_names']
            },
            'text_statistics': {
                'avg_abstract_length': round(self.df['abstract_length'].mean(), 0),
                'median_abstract_length': round(self.df['abstract_length'].median(), 0),
                'avg_title_length': round(self.df['title_length'].mean(), 0),
                'avg_claim_length': round(self.df['claim_length'].mean(), 0)
            }
        }
        
        return stats
    
    def analyze_assignees(self) -> dict:
        """Analyze patent assignees (companies, universities, etc.)."""
        
        # Flatten assignee lists
        all_assignees = []
        for assignees in self.df['assignee_names'].dropna():
            if isinstance(assignees, str):
                # Handle string representation of list
                assignees = eval(assignees) if assignees.startswith('[') else [assignees]
            if isinstance(assignees, list):
                all_assignees.extend(assignees)
        
        assignee_counts = Counter(all_assignees)
        
        return {
            'total_unique_assignees': len(assignee_counts),
            'top_20_assignees': dict(assignee_counts.most_common(20)),
            'single_patent_assignees': sum(1 for count in assignee_counts.values() if count == 1)
        }
    
    def analyze_cpc_codes(self) -> dict:
        """Analyze CPC classification codes."""
        
        # Flatten CPC code lists
        all_cpcs = []
        for cpcs in self.df['cpc_codes'].dropna():
            if isinstance(cpcs, str):
                cpcs = eval(cpcs) if cpcs.startswith('[') else [cpcs]
            if isinstance(cpcs, list):
                all_cpcs.extend(cpcs)
        
        cpc_counts = Counter(all_cpcs)
        
        # Group by main class (first 4 characters)
        main_class_counts = Counter(cpc[:4] if len(cpc) >= 4 else cpc for cpc in all_cpcs)
        
        return {
            'total_cpc_codes': len(all_cpcs),
            'unique_cpc_codes': len(cpc_counts),
            'top_20_cpc_codes': dict(cpc_counts.most_common(20)),
            'main_class_distribution': dict(main_class_counts.most_common(10))
        }
    
    def analyze_temporal_trends(self) -> dict:
        """Analyze patent trends over time."""
        
        # Patents by year
        filing_by_year = self.df.groupby('filing_year').size().to_dict()
        grant_by_year = self.df.groupby('grant_year').size().to_dict()
        
        # Calculate grant lag (filing to grant time)
        grant_lag = (
            pd.to_datetime(self.df['grant_date'], format='%Y%m%d', errors='coerce') -
            pd.to_datetime(self.df['filing_date'], format='%Y%m%d', errors='coerce')
        ).dt.days / 365.25
        
        return {
            'patents_by_filing_year': filing_by_year,
            'patents_by_grant_year': grant_by_year,
            'avg_grant_lag_years': round(grant_lag.mean(), 2) if not grant_lag.isna().all() else None,
            'median_grant_lag_years': round(grant_lag.median(), 2) if not grant_lag.isna().all() else None
        }
    
    def identify_key_terms(self, top_n: int = 50) -> dict:
        """Extract most common technical terms from abstracts."""
        
        # Combine all abstracts
        all_text = ' '.join(self.df['abstract_text'].dropna().astype(str).str.lower())
        
        # Common technical terms (simple extraction)
        # In production, use NLP libraries like spaCy or NLTK
        words = all_text.split()
        
        # Filter: length > 4, not common words
        common_words = {'that', 'with', 'from', 'this', 'which', 'such', 'have', 
                       'were', 'said', 'been', 'their', 'than', 'other', 'also',
                       'more', 'about', 'into', 'through', 'when', 'where'}
        
        filtered_words = [
            w.strip('.,;:()[]{}') 
            for w in words 
            if len(w) > 4 and w not in common_words
        ]
        
        term_counts = Counter(filtered_words)
        
        return {
            'total_terms': len(filtered_words),
            'unique_terms': len(term_counts),
            f'top_{top_n}_terms': dict(term_counts.most_common(top_n))
        }
    
    def methane_pyrolysis_specific_analysis(self) -> dict:
        """Analyze methane pyrolysis-specific content."""
        
        # Keywords to search for
        keywords = {
            'reactor_types': ['molten', 'plasma', 'fluidized', 'packed bed', 'tubular', 
                            'membrane', 'catalytic', 'thermal'],
            'catalysts': ['catalyst', 'nickel', 'iron', 'carbon', 'platinum', 
                         'palladium', 'cobalt', 'metal'],
            'temperatures': ['temperature', 'heating', 'thermal', 'heat'],
            'products': ['hydrogen', 'carbon black', 'carbon', 'graphite', 'graphene'],
            'processes': ['pyrolysis', 'decomposition', 'cracking', 'thermolysis']
        }
        
        results = {}
        abstracts_lower = self.df['abstract_text'].fillna('').str.lower()
        
        for category, terms in keywords.items():
            category_results = {}
            for term in terms:
                count = abstracts_lower.str.contains(term, regex=False).sum()
                if count > 0:
                    category_results[term] = int(count)
            results[category] = category_results
        
        return results
    
    def generate_plots(self):
        """Generate visualization plots."""
        
        if not PLOTTING_AVAILABLE:
            print("Skipping plots: matplotlib/seaborn not installed")
            return
        
        # Set style
        sns.set_style("whitegrid")
        plt.rcParams['figure.figsize'] = (12, 8)
        
        # Create subplots
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        
        # Plot 1: Patents by filing year
        filing_by_year = self.df.groupby('filing_year').size()
        axes[0, 0].bar(filing_by_year.index, filing_by_year.values, color='steelblue')
        axes[0, 0].set_title('Patents by Filing Year', fontsize=14, fontweight='bold')
        axes[0, 0].set_xlabel('Year')
        axes[0, 0].set_ylabel('Number of Patents')
        axes[0, 0].tick_params(axis='x', rotation=45)
        
        # Plot 2: Top assignees
        all_assignees = []
        for assignees in self.df['assignee_names'].dropna():
            if isinstance(assignees, str):
                assignees = eval(assignees) if assignees.startswith('[') else [assignees]
            if isinstance(assignees, list):
                all_assignees.extend(assignees)
        
        top_assignees = pd.Series(all_assignees).value_counts().head(15)
        axes[0, 1].barh(range(len(top_assignees)), top_assignees.values, color='coral')
        axes[0, 1].set_yticks(range(len(top_assignees)))
        axes[0, 1].set_yticklabels(top_assignees.index, fontsize=9)
        axes[0, 1].set_title('Top 15 Patent Assignees', fontsize=14, fontweight='bold')
        axes[0, 1].set_xlabel('Number of Patents')
        axes[0, 1].invert_yaxis()
        
        # Plot 3: Abstract length distribution
        axes[1, 0].hist(self.df['abstract_length'].dropna(), bins=50, color='lightgreen', edgecolor='black')
        axes[1, 0].set_title('Abstract Length Distribution', fontsize=14, fontweight='bold')
        axes[1, 0].set_xlabel('Abstract Length (characters)')
        axes[1, 0].set_ylabel('Frequency')
        axes[1, 0].axvline(self.df['abstract_length'].mean(), color='red', 
                          linestyle='--', label=f'Mean: {self.df["abstract_length"].mean():.0f}')
        axes[1, 0].legend()
        
        # Plot 4: Top CPC codes
        all_cpcs = []
        for cpcs in self.df['cpc_codes'].dropna():
            if isinstance(cpcs, str):
                cpcs = eval(cpcs) if cpcs.startswith('[') else [cpcs]
            if isinstance(cpcs, list):
                all_cpcs.extend([cpc[:7] if len(cpc) > 7 else cpc for cpc in cpcs])
        
        top_cpcs = pd.Series(all_cpcs).value_counts().head(15)
        axes[1, 1].barh(range(len(top_cpcs)), top_cpcs.values, color='mediumpurple')
        axes[1, 1].set_yticks(range(len(top_cpcs)))
        axes[1, 1].set_yticklabels(top_cpcs.index, fontsize=9)
        axes[1, 1].set_title('Top 15 CPC Classification Codes', fontsize=14, fontweight='bold')
        axes[1, 1].set_xlabel('Frequency')
        axes[1, 1].invert_yaxis()
        
        plt.tight_layout()
        
        # Save plot
        plot_path = self.output_dir / f'patent_analysis_{datetime.now().strftime("%Y%m%d")}.png'
        plt.savefig(plot_path, dpi=300, bbox_inches='tight')
        print(f"Plots saved to: {plot_path}")
        plt.close()
    
    def generate_full_report(self) -> dict:
        """Generate complete analysis report."""
        
        print("Generating comprehensive patent data analysis...")
        print("="*60)
        
        report = {
            'analysis_timestamp': datetime.now().isoformat(),
            'data_source': str(self.data_path),
            'summary_statistics': self.generate_summary_statistics(),
            'assignee_analysis': self.analyze_assignees(),
            'cpc_analysis': self.analyze_cpc_codes(),
            'temporal_trends': self.analyze_temporal_trends(),
            'key_terms': self.identify_key_terms(top_n=30),
            'methane_pyrolysis_analysis': self.methane_pyrolysis_specific_analysis()
        }
        
        # Save report
        report_path = self.output_dir / f'patent_analysis_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
        with open(report_path, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        print(f"Analysis report saved to: {report_path}")
        
        # Generate plots
        self.generate_plots()
        
        # Print summary to console
        self._print_summary(report)
        
        return report
    
    def _print_summary(self, report: dict):
        """Print formatted summary to console."""
        
        print("\n" + "="*60)
        print("PATENT DATASET ANALYSIS SUMMARY")
        print("="*60)
        
        # Overview
        overview = report['summary_statistics']['dataset_overview']
        print(f"\n📊 Dataset Overview:")
        print(f"  Total Patents: {overview['total_patents']:,}")
        print(f"  Unique Patents: {overview['unique_publication_numbers']:,}")
        print(f"  Date Range: {overview['date_range']['earliest_filing']} - {overview['date_range']['latest_filing']}")
        
        # Quality
        quality = report['summary_statistics']['data_quality']
        print(f"\n✅ Data Quality:")
        print(f"  Missing Abstracts: {quality['missing_abstracts']} ({quality['missing_abstracts_pct']}%)")
        print(f"  Missing Claims: {quality['missing_claims']}")
        print(f"  Quality Status: {'PASS' if quality['missing_abstracts_pct'] < 10 else 'REVIEW'}")
        
        # Text stats
        text_stats = report['summary_statistics']['text_statistics']
        print(f"\n📝 Text Statistics:")
        print(f"  Avg Abstract Length: {text_stats['avg_abstract_length']:.0f} chars")
        print(f"  Avg Claim Length: {text_stats['avg_claim_length']:.0f} chars")
        
        # Top assignees
        assignees = report['assignee_analysis']['top_20_assignees']
        print(f"\n🏢 Top 5 Patent Assignees:")
        for i, (assignee, count) in enumerate(list(assignees.items())[:5], 1):
            print(f"  {i}. {assignee}: {count} patents")
        
        # Methane pyrolysis specific
        mp_analysis = report['methane_pyrolysis_analysis']
        print(f"\n🔬 Methane Pyrolysis Content:")
        for category, terms in mp_analysis.items():
            if terms:
                top_term, count = max(terms.items(), key=lambda x: x[1])
                print(f"  {category}: '{top_term}' appears in {count} patents")
        
        print("\n" + "="*60)


def main():
    """Main execution function."""
    
    # Find most recent patent data file
    output_dir = Path('patent_data_output')
    
    if not output_dir.exists():
        print("ERROR: patent_data_output directory not found.")
        print("Please run patent_acquisition.py first.")
        sys.exit(1)
    
    # Look for CSV files (most human-readable)
    csv_files = list(output_dir.glob('methane_pyrolysis_patents_*.csv'))
    
    if not csv_files:
        print("ERROR: No patent data files found.")
        print("Please run patent_acquisition.py first.")
        sys.exit(1)
    
    # Use most recent file
    latest_file = max(csv_files, key=lambda p: p.stat().st_mtime)
    print(f"Analyzing: {latest_file}")
    print()
    
    # Run analysis
    analyzer = PatentDataAnalyzer(latest_file)
    report = analyzer.generate_full_report()
    
    print("\n✅ Analysis complete!")
    print(f"📁 Results saved to: analysis_output/")


if __name__ == "__main__":
    main()
