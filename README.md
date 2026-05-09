# Session-Based Rental Product Recommendation

## Business Overview

This project solves a **session-based recommendation problem** for a children's product rental marketplace. The goal is to predict the next 6 products a user will browse during their session, utilizing raw web analytics logs from Yandex Metrica.

Instead of traditional collaborative filtering which suffers from the "Cold Start" problem, this project implements an advanced **Heuristic Maximum Coverage Strategy** that balances session relevance with catalog exploration.

### Key Achievement

- **97%+ catalog coverage** - avoids over-recommending popular items
- Dynamically infers user intent from clickstreams
- Cycles through less-frequently recommended products

---

## Methodology & Architecture

### 1. **NLP Category Matching**

- Mapped Russian product titles and URL slugs to uniform intent categories
- Categories: strollers, car seats, swings, cocoons, playpens, chairs, toys, cradles, electric
- Pattern-based matching on product name + main_category

### 2. **Session Intent Extraction**

- Analyzed user clickstreams from Yandex Metrica logs
- URL path matching to infer user search intent
- Dynamic category inference per session

### 3. **Maximum Coverage Algorithm**

- **Phase 1:** Prioritize products matching session categories (up to 3 categories)
- **Phase 2:** Fill remaining slots with least-frequently recommended items
- **Result:** Balanced recommendations that explore the catalog while staying relevant

---

## Repository Structure

```
rental-rec-system/
├── data/                   # CSV data from Kaggle (not pushed to GitHub)
├── outputs/                # Generated submission.csv
├── src/                    # Source code
│   ├── recommender.py      # Core MaximumCoverageRecommender class
│   └── main.py             # End-to-end pipeline
├── notebooks/              # Jupyter notebooks & EDA
├── requirements.txt        # Python dependencies
├── README.md               # This file
└── .gitignore              # Git ignore rules
```

---

## How to Run Locally

### Prerequisites

- Python 3.7+
- pip package manager

### Setup Instructions

**1. Clone the repository:**

```bash
git clone https://github.com/YOUR_USERNAME/rental-session-recsys.git
cd rental-rec-system
```

**2. Download dataset:**

- Visit [Kaggle Competition](https://www.kaggle.com/competitions/rental-product-recommendation-system)
- Download the dataset files
- Unzip and place all `.csv` files in the `data/` folder

**3. Create virtual environment:**

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

**4. Install dependencies:**

```bash
pip install -r requirements.txt
```

**5. Run the pipeline:**

```bash
cd src
python main.py
```

**6. Check results:**

- Predictions will be saved in `outputs/submission.csv`
- Format: `visit_id, product_ids` (space-separated product IDs)

---

## Expected Output

The pipeline generates a submission file with:

- **Column 1:** `visit_id` - unique session identifier
- **Column 2:** `product_ids` - 6 recommended products (space-separated)

Example:

```
visit_id,product_ids
1,123 456 789 234 567 890
2,111 222 333 444 555 666
```

---

## Algorithm Details

### MaximumCoverageRecommender Class

**Initialization:**

- Builds category-to-products mapping
- Creates cycled iterators (shuffled product order per category)
- Initializes usage tracking counters

**Recommendation Method:**

- Input: session_id, session_categories, n (default=6)
- Output: List of n recommended product IDs

**Key Features:**

- Stateful tracking of product usage
- Intelligent cycling to prevent repetition
- Fallback to least-used products
- Honors session intent while exploring catalog

---

## Data Files

The project expects these CSV files in `data/`:

- `new_site_products.csv` - Product catalog with name, main_category, id
- `metrika_visits_test.csv` - Test visits with visit_id
- `metrika_hits_test.csv` - Web analytics hits with URLs and session info

---

## Technologies Used

- **pandas** - Data manipulation and analysis
- **numpy** - Numerical computations
- **Python 3** - Core programming language

---

## Notes

- Do NOT push `data/*.csv` files to GitHub (they exceed size limits)
- The `.gitignore` file automatically excludes data and venv folders
- Use `pip freeze > requirements.txt` after installing new packages
- Update `README.md` if algorithm logic changes

---

## License

This project is open source and available under the MIT License.

---

**Happy Recommending!**
