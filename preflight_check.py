#!/usr/bin/env python3
"""
Pre-flight Check Script
Validates GCP setup and dependencies before running patent acquisition
"""

import os
import sys
import subprocess
from pathlib import Path


class PreFlightChecker:
    """Validates environment setup for patent acquisition."""
    
    def __init__(self):
        self.checks_passed = 0
        self.checks_failed = 0
        self.warnings = []
        
    def print_header(self, text):
        """Print formatted header."""
        print(f"\n{'='*60}")
        print(f"  {text}")
        print(f"{'='*60}\n")
    
    def print_check(self, name, passed, message=""):
        """Print check result."""
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status}: {name}")
        if message:
            print(f"       {message}")
        
        if passed:
            self.checks_passed += 1
        else:
            self.checks_failed += 1
    
    def check_python_version(self):
        """Check Python version."""
        version = sys.version_info
        required = (3, 8)
        
        passed = version >= required
        message = f"Python {version.major}.{version.minor}.{version.micro}"
        
        if not passed:
            message += f" (Required: >= {required[0]}.{required[1]})"
        
        self.print_check("Python Version", passed, message)
        return passed
    
    def check_gcloud_cli(self):
        """Check if gcloud CLI is installed."""
        try:
            result = subprocess.run(
                ['gcloud', '--version'],
                capture_output=True,
                text=True,
                timeout=5
            )
            passed = result.returncode == 0
            version = result.stdout.split('\n')[0] if passed else ""
            
            self.print_check("Google Cloud SDK (gcloud)", passed, version)
            return passed
        except (FileNotFoundError, subprocess.TimeoutExpired):
            self.print_check(
                "Google Cloud SDK (gcloud)", 
                False, 
                "gcloud not found in PATH. Install: https://cloud.google.com/sdk/install"
            )
            return False
    
    def check_gcp_authentication(self):
        """Check if GCP authentication is set up."""
        try:
            result = subprocess.run(
                ['gcloud', 'auth', 'list'],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            # Check if any account is active
            passed = 'ACTIVE' in result.stdout
            
            if passed:
                # Extract active account
                for line in result.stdout.split('\n'):
                    if 'ACTIVE' in line:
                        account = line.split()[1] if len(line.split()) > 1 else "Unknown"
                        message = f"Active account: {account}"
                        break
            else:
                message = "No active account. Run: gcloud auth login"
            
            self.print_check("GCP Authentication", passed, message)
            return passed
        except (FileNotFoundError, subprocess.TimeoutExpired):
            self.print_check("GCP Authentication", False, "Cannot verify (gcloud not available)")
            return False
    
    def check_gcp_project(self):
        """Check if GCP project is configured."""
        try:
            result = subprocess.run(
                ['gcloud', 'config', 'get-value', 'project'],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            project_id = result.stdout.strip()
            passed = bool(project_id) and project_id != '(unset)'
            
            message = f"Project: {project_id}" if passed else "No project set. Run: gcloud config set project PROJECT_ID"
            
            self.print_check("GCP Project Configuration", passed, message)
            return passed
        except (FileNotFoundError, subprocess.TimeoutExpired):
            self.print_check("GCP Project Configuration", False, "Cannot verify")
            return False
    
    def check_python_packages(self):
        """Check required Python packages."""
        required_packages = {
            'google.cloud.bigquery': 'google-cloud-bigquery',
            'google.cloud.storage': 'google-cloud-storage',
            'pandas': 'pandas',
            'pyarrow': 'pyarrow'
        }
        
        all_installed = True
        missing = []
        
        for import_name, package_name in required_packages.items():
            try:
                __import__(import_name)
            except ImportError:
                all_installed = False
                missing.append(package_name)
        
        if all_installed:
            message = "All required packages installed"
        else:
            message = f"Missing: {', '.join(missing)}. Run: pip install -r requirements.txt"
        
        self.print_check("Python Packages", all_installed, message)
        return all_installed
    
    def check_bigquery_api(self):
        """Check if BigQuery API is enabled."""
        try:
            result = subprocess.run(
                ['gcloud', 'services', 'list', '--enabled', '--filter=bigquery'],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            passed = 'bigquery' in result.stdout.lower()
            message = "BigQuery API enabled" if passed else "BigQuery API not enabled. Run: gcloud services enable bigquery.googleapis.com"
            
            self.print_check("BigQuery API", passed, message)
            return passed
        except (FileNotFoundError, subprocess.TimeoutExpired):
            self.warnings.append("Could not verify BigQuery API status")
            self.print_check("BigQuery API", True, "Cannot verify (assuming enabled)")
            return True
    
    def check_storage_api(self):
        """Check if Cloud Storage API is enabled."""
        try:
            result = subprocess.run(
                ['gcloud', 'services', 'list', '--enabled', '--filter=storage'],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            passed = 'storage' in result.stdout.lower()
            message = "Cloud Storage API enabled" if passed else "Storage API not enabled. Run: gcloud services enable storage.googleapis.com"
            
            self.print_check("Cloud Storage API", passed, message)
            return passed
        except (FileNotFoundError, subprocess.TimeoutExpired):
            self.warnings.append("Could not verify Storage API status")
            self.print_check("Cloud Storage API", True, "Cannot verify (assuming enabled)")
            return True
    
    def check_output_directory(self):
        """Check if output directory exists or can be created."""
        output_dir = Path('patent_data_output')
        
        if output_dir.exists():
            passed = True
            message = "Directory exists"
        else:
            try:
                output_dir.mkdir(exist_ok=True)
                passed = True
                message = "Directory created"
            except Exception as e:
                passed = False
                message = f"Cannot create directory: {e}"
        
        self.print_check("Output Directory", passed, message)
        return passed
    
    def check_internet_connectivity(self):
        """Check internet connectivity to Google Cloud."""
        try:
            import socket
            socket.create_connection(("8.8.8.8", 53), timeout=3)
            passed = True
            message = "Internet connectivity OK"
        except OSError:
            passed = False
            message = "No internet connection detected"
        
        self.print_check("Internet Connectivity", passed, message)
        return passed
    
    def check_disk_space(self):
        """Check available disk space."""
        import shutil
        
        try:
            stat = shutil.disk_usage('.')
            free_gb = stat.free / (1024**3)
            
            required_gb = 2.0
            passed = free_gb >= required_gb
            
            message = f"{free_gb:.1f} GB available"
            if not passed:
                message += f" (Need at least {required_gb} GB)"
            
            self.print_check("Disk Space", passed, message)
            return passed
        except Exception as e:
            self.warnings.append(f"Could not check disk space: {e}")
            return True
    
    def run_all_checks(self):
        """Run all pre-flight checks."""
        self.print_header("Pre-Flight Check: Patent Acquisition Setup")
        
        print("Running system checks...\n")
        
        # Critical checks (must pass)
        critical_checks = [
            ("Python Version", self.check_python_version),
            ("Internet Connectivity", self.check_internet_connectivity),
            ("Google Cloud SDK", self.check_gcloud_cli),
            ("GCP Authentication", self.check_gcp_authentication),
            ("GCP Project", self.check_gcp_project),
            ("Python Packages", self.check_python_packages),
            ("Output Directory", self.check_output_directory),
            ("Disk Space", self.check_disk_space),
        ]
        
        # Optional checks (warnings only)
        optional_checks = [
            ("BigQuery API", self.check_bigquery_api),
            ("Cloud Storage API", self.check_storage_api),
        ]
        
        # Run checks
        for name, check_func in critical_checks + optional_checks:
            check_func()
        
        # Print summary
        self.print_summary()
        
        return self.checks_failed == 0
    
    def print_summary(self):
        """Print check summary."""
        print(f"\n{'='*60}")
        print("SUMMARY")
        print(f"{'='*60}\n")
        
        print(f"✅ Checks Passed: {self.checks_passed}")
        print(f"❌ Checks Failed: {self.checks_failed}")
        
        if self.warnings:
            print(f"⚠️  Warnings: {len(self.warnings)}")
            for warning in self.warnings:
                print(f"    - {warning}")
        
        print()
        
        if self.checks_failed == 0:
            print("🎉 All checks passed! You're ready to run patent_acquisition.py")
            print("\nNext steps:")
            print("  1. Review the configuration in patent_acquisition.py")
            print("  2. Run: python patent_acquisition.py")
            print("  3. Monitor the logs and BigQuery console")
        else:
            print("⚠️  Some checks failed. Please address the issues above before proceeding.")
            print("\nCommon fixes:")
            print("  - Install gcloud: https://cloud.google.com/sdk/install")
            print("  - Run: gcloud auth login")
            print("  - Run: gcloud config set project YOUR_PROJECT_ID")
            print("  - Run: pip install -r requirements.txt")
        
        print(f"\n{'='*60}\n")


def main():
    """Main execution."""
    checker = PreFlightChecker()
    success = checker.run_all_checks()
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
