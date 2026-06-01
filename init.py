#!/usr/bin/env python3
"""
Initialization script for Hugging Face Spaces
Runs the pipeline if data doesn't exist, then starts the Streamlit app
"""

import os
import subprocess
import sys

def main():
    print("🚀 Patent Data Pipeline - Hugging Face Space Initializer")
    print("=" * 60)
    
    # Check if database exists
    db_exists = os.path.exists("patent_data.db")
    
    if not db_exists:
        print("\n📥 Database not found. Running pipeline to generate data...")
        print("-" * 60)
        try:
            subprocess.run([sys.executable, "run_pipeline.py"], check=True)
            print("\n✅ Pipeline completed successfully!")
        except subprocess.CalledProcessError as e:
            print(f"\n❌ Pipeline failed: {e}")
            sys.exit(1)
    else:
        print("\n✅ Database found. Skipping pipeline.")
    
    print("\n" + "=" * 60)
    print("🎨 Starting Streamlit dashboard...")
    print("-" * 60)
    
    # Run Streamlit
    subprocess.run([
        sys.executable, "-m", "streamlit", "run", "app.py",
        "--server.port", "7860",
        "--server.address", "0.0.0.0"
    ])

if __name__ == "__main__":
    main()
