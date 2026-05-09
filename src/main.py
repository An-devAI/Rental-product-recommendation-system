"""
Main pipeline for Session-Based Product Recommendation.

This script orchestrates the entire recommendation workflow:
1. Load product and session data
2. Process products and categorize them
3. Extract session intents from user clickstreams
4. Generate recommendations using Maximum Coverage algorithm
5. Export submission file
"""

import pandas as pd
from collections import defaultdict
import re
import sys
import os

# Add parent directory to path to import recommender module
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from recommender import MaximumCoverageRecommender, enhanced_categorize_product


def extract_session_categories(urls):
    """
    Extract product categories from user's session URLs.
    
    Maps URL slugs to standardized product categories.
    
    Args:
        urls: List of URLs from user's browsing session
        
    Returns:
        List of extracted categories
    """
    categories = set()
    direct_map = {
        'kacheli': 'swing', 
        'kokon': 'cocoon', 
        'kolyask': 'stroller',
        'avtokresl': 'car_seat', 
        'manezh': 'playpen', 
        'stul': 'chair', 
        'igrush': 'toy', 
        'lyulk': 'cradle', 
        '4moms': 'electric'
    }
    
    for url in urls:
        if not isinstance(url, str): 
            continue
        url_lower = url.lower()
        for keyword, category in direct_map.items():
            if keyword in url_lower: 
                categories.add(category)
    
    return list(categories)


def main():
    """Execute the recommendation pipeline."""
    print("Session-Based Rental Product Recommendation Pipeline")
    
    try:
        print("\n1. Loading data...")
        new_products = pd.read_csv('../data/new_site_products.csv')
        test_visits = pd.read_csv('../data/metrika_visits_test.csv')
        hits_test = pd.read_csv('../data/metrika_hits_test.csv')
        print(f"   Loaded {len(new_products)} products")
        print(f"   Loaded {len(test_visits)} test visits")
        print(f"   Loaded {len(hits_test)} test hits")

        print("\n2. Processing products...")
        new_products['product_id'] = new_products['id'].astype(str)
        new_products['categories'] = new_products.apply(
            lambda x: enhanced_categorize_product(x['name'], x.get('main_category', '')), 
            axis=1
        )
        print(f"   Categorized {len(new_products)} products")

        # Build category -> products mapping
        category_products = defaultdict(list)
        for _, row in new_products.iterrows():
            for cat in row['categories']:
                category_products[cat].append(row['product_id'])
        print(f"   Created {len(category_products)} category groups")

        print("\n3. Initializing Recommender...")
        recommender = MaximumCoverageRecommender(new_products, category_products)
        print("   Maximum Coverage Recommender initialized")

        print("\n4. Processing Sessions...")
        hits_test['session_id'] = hits_test['watch_id'].astype(str)
        session_data = {}
        for session_id, group in hits_test.groupby('session_id'):
            session_data[session_id] = extract_session_categories(
                group['url'].dropna().tolist()
            )
        print(f"   Extracted intent from {len(session_data)} sessions")

        print("\n5. Generating Predictions...")
        submission_data = []
        for visit_id in test_visits['visit_id'].unique():
            session_id = str(visit_id)
            session_cats = session_data.get(session_id, [])
            recommendations = recommender.select_products(session_id, session_cats, 6)
            submission_data.append({
                'visit_id': visit_id, 
                'product_ids': ' '.join(recommendations)
            })

        submission_df = pd.DataFrame(submission_data, columns=['visit_id', 'product_ids'])
        output_path = '../outputs/submission.csv'
        submission_df.to_csv(output_path, index=False)
        
        print(f"   Generated predictions for {len(submission_df)} visits")
        print(f"SUCCESS! Predictions saved to: {output_path}")
        
    except Exception as e:
        print(f"\nERROR: {str(e)}")
        raise


if __name__ == "__main__":
    main()
