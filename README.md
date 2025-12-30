# EHR Duplicate Detection and Data Quality Testing

This project demonstrates techniques for detecting and resolving duplicate patient records in Electronic Health Record (EHR) systems. It includes tools for generating synthetic test data with deliberate data quality issues, detecting duplicates using multiple methods, and an interactive web interface for reviewing and merging duplicate records.

## Overview

The project consists of three main components:

1. **Data Generation** (`create_db.ipynb`): Creates a synthetic EHR database with intentional data quality issues for testing duplicate detection algorithms
2. **Duplicate Detection Analysis** (`find_duplicates_2.ipynb`): Jupyter notebook demonstrating various duplicate detection methods
3. **Interactive Web App** (`duplicate_detector_app.py`): A Gradio-based web application for interactively detecting and merging duplicate records

## Features

### Data Quality Issues Generated

The synthetic data generator creates realistic data quality problems including:

- **Duplicate Records**: Same person with different UUIDs
- **Near-Duplicates**: Slightly misspelled names with same or different dates of birth
- **ID Linkage Problems**: Orphan records, near-match UUIDs, duplicate registration IDs
- **Temporal Inconsistencies**: Registration dates before birth dates, invalid date ranges
- **Missing Data**: Non-random missing values based on collectors/facilities
- **Categorical Errors**: Invalid gender values, inconsistent facility names

### Duplicate Detection Methods

1. **Exact Matching**:
   - Same full name + date of birth with different member UUID
   - Same registration ID with different member UUID

2. **Fuzzy Matching**:
   - Similar names (≥0.85 similarity) with same date of birth
   - Similar names regardless of date of birth

## Project Structure

```
gcc-workshop/
├── create_db.ipynb              # Generate synthetic EHR database
├── find_duplicates_2.ipynb      # Comprehensive duplicate detection analysis
├── duplicate_detector_app.py    # Gradio web application
├── requirements.txt              # Python dependencies
├── ehr_test.db                  # Generated SQLite database
├── patients.db                  # Additional database file
└── README.md                    # This file
```

## Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Setup

1. Clone or download this repository

2. Install required dependencies:
```bash
pip install -r requirements.txt
```

The main dependencies are:
- `pandas` - Data manipulation and analysis
- `gradio` - Web application framework
- `ipykernel` - Jupyter notebook support
- `matplotlib` - Data visualization (optional)

## Usage

### 1. Generate Synthetic EHR Database

Run the `create_db.ipynb` notebook to generate test data:

```bash
jupyter notebook create_db.ipynb
```

Or use JupyterLab:
```bash
jupyter lab create_db.ipynb
```

**What it does:**
- Creates a SQLite database (`ehr_test.db`) with three tables:
  - `registrations`: Patient registration records
  - `program_vaccination`: Vaccination records
  - `program_data`: General program activity records
- Generates 3,000-5,000 registration records with deliberate duplicates and errors

**Configuration:**
- Random seed is set to 42 for reproducibility
- You can adjust `NUM_REGISTRATIONS`, `NUM_VACCINATIONS`, and `NUM_PROGRAM_DATA` in the notebook

### 2. Analyze Duplicates

Run the analysis notebook:
```bash
jupyter notebook find_duplicates_2.ipynb
```

### 3. Interactive Web Application

Launch the Gradio web app for interactive duplicate detection and merging:

```bash
python duplicate_detector_app.py
```

The app will start and display a URL (typically `http://localhost:7860`). Open this URL in your web browser.

**Features:**
- **Match Type Selection**: Choose from 4 different duplicate detection methods
- **Adjustable Threshold**: Set similarity threshold for fuzzy matching (0.5-1.0)
- **Side-by-Side Comparison**: View matched records next to each other
- **One-Click Merging**: Click "🔗 Merge This Match" button next to any match
- **Merge Results**: See merged records with combined data

**How to Use:**
1. Select a match type (e.g., "Exact: Same Name + DOB")
2. Adjust similarity threshold if using fuzzy matching
3. Click "🔍 Detect Duplicates"
4. Review matches displayed side-by-side
5. Click "🔗 Merge This Match" next to any match you want to merge
6. View merged records in the results section

## Database Schema

### `registrations` Table
- `member_uuid` (PRIMARY KEY): Unique identifier for each patient
- `registration_id`: Registration identifier (may have duplicates)
- `f_name`, `m_name`, `l_name`, `full_name`: Patient name fields
- `gender`: Patient gender
- `date_of_birth`: Date of birth
- `registration_timestamp`: When record was created
- `collector_user_id`: User who created the record
- `registration_source`: Source of registration (mobile app, web portal, etc.)
- `location`: Facility/location name
- `is_active`: Active status flag

### `program_vaccination` Table
- `vaccination_id` (PRIMARY KEY AUTOINCREMENT)
- `member_uuid`: Links to registrations table
- `vaccine_name`: Name of vaccine
- `dose_number`: Dose number
- `date_administered`: When vaccine was given
- `facility`: Facility name
- `recorded_by_user_id`: User who recorded the vaccination
- `entry_timestamp`: When record was created

### `program_data` Table
- `program_data_id` (PRIMARY KEY AUTOINCREMENT)
- `member_uuid`: Links to registrations table
- `form_type`: Type of form/visit
- `visit_date`: Date of visit
- `gestational_age_weeks`: Gestational age (for pregnancy-related forms)
- `diagnosis_code`: Diagnosis code
- `symptoms_free_text`: Free text symptoms
- `source`: Data source
- `entry_timestamp`: When record was created

## Data Quality Issues Included

The synthetic data includes these deliberate issues for testing:

1. **Duplicate Persons**:
   - Same name + DOB with different UUIDs
   - Misspelled names with same DOB
   - Misspelled names with different DOBs

2. **ID Problems**:
   - Orphan records (UUIDs not in registrations)
   - Near-match UUIDs (one character different)
   - Multiple records with same registration_id but different UUIDs

3. **Temporal Issues**:
   - Registration dates before birth dates
   - Vaccination dates before birth dates
   - Visit dates before registration dates

4. **Data Completeness**:
   - Missing registration IDs
   - Missing dates of birth
   - Missing diagnosis codes (patterned by form type)

5. **Categorical Errors**:
   - Invalid gender values
   - Inconsistent facility name formats
   - Typos in vaccine names

## Example Workflow

1. **Generate Data**:
   ```python
   # Run create_db.ipynb
   # This creates ehr_test.db with ~5,000 registrations
   ```

2. **Detect Duplicates**:
   ```python
   # Option A: Use the web app
   python duplicate_detector_app.py
   
   # Option B: Use the notebook
   jupyter notebook find_duplicates_2.ipynb
   ```

3. **Review and Merge**:
   - In the web app, click merge buttons next to matches
   - Review merged records
   - Export or save merged data as needed

## Technical Details

### Fuzzy Matching Algorithm

The fuzzy matching uses Python's `difflib.SequenceMatcher` to calculate similarity ratios:
- Similarity threshold: 0.85 (configurable)
- Compares first names and last names separately
- Matches are found if either first OR last name similarity ≥ threshold

### Merge Logic

When merging records:
- Takes first non-null value for each field
- Keeps the first record's UUID as primary
- Tracks which UUIDs were merged
- Preserves all unique information from merged records

## Troubleshooting

**Database not found:**
- Run `create_db.ipynb` first to generate `ehr_test.db`

**No matches found:**
- Try different match types
- Lower the similarity threshold for fuzzy matching
- Check that the database has been populated

**Gradio app won't start:**
- Ensure port 7860 is available
- Try changing the port in `duplicate_detector_app.py`:
  ```python
  app.launch(share=False, server_name="0.0.0.0", server_port=7861)
  ```

**Import errors:**
- Make sure all dependencies are installed: `pip install -r requirements.txt`

## Future Enhancements

Potential improvements:
- Semantic search using language models
- Hybrid search combining fuzzy and semantic matching
- Automated merge suggestions based on confidence scores
- Export merged records back to database
- Batch merge operations
- Evaluation framework to score detection algorithms

## License

This is a demonstration/educational project. Use as needed for learning and testing duplicate detection techniques.

## Contributing

This is a workshop/learning project. Feel free to experiment and extend it!

## Notes

See `Notes.md` for additional ideas and concepts explored in this project.

