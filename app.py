from flask import Flask, render_template, request, jsonify, send_from_directory
from flask_cors import CORS
import pandas as pd
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier, plot_tree
from sklearn.naive_bayes import GaussianNB
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from mlxtend.frequent_patterns import apriori, association_rules
import os
import json
import base64
from io import BytesIO
import warnings
warnings.filterwarnings('ignore')

app = Flask(__name__)
CORS(app)

# Global variables to store analysis results
analysis_results = {}
df_global = None

def run_analysis():
    """Run the complete retail analysis and store results"""
    global analysis_results, df_global
    
    try:
        # Load data
        df = pd.read_excel('data/online_retail_II.xlsx')
        
        # Basic preprocessing
        df.dropna(subset=['Customer ID'], inplace=True)
        df['Customer ID'] = df['Customer ID'].astype(int)
        df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])
        df = df[~df['Invoice'].astype(str).str.startswith('C')]
        df = df[df['Quantity'] > 0]
        df = df[df['Price'] > 0]
        df['TotalPrice'] = df['Quantity'] * df['Price']
        
        df_global = df.copy()
        
        # Store basic info
        analysis_results['data_info'] = {
            'total_records': len(df),
            'total_customers': df['Customer ID'].nunique(),
            'total_products': df['StockCode'].nunique(),
            'total_countries': df['Country'].nunique(),
            'date_range': f"{df['InvoiceDate'].min().strftime('%Y-%m-%d')} to {df['InvoiceDate'].max().strftime('%Y-%m-%d')}",
            'total_revenue': f"${df['TotalPrice'].sum():,.2f}"
        }
        
        # EDA Analysis
        monthly_sales = df.set_index('InvoiceDate').resample('ME')['TotalPrice'].sum()
        top_countries = df.groupby('Country')['TotalPrice'].sum().nlargest(10)
        
        analysis_results['eda'] = {
            'monthly_sales': {
                'dates': [d.strftime('%Y-%m') for d in monthly_sales.index],
                'values': monthly_sales.values.tolist()
            },
            'top_countries': {
                'countries': top_countries.index.tolist(),
                'values': top_countries.values.tolist()
            }
        }
        
        # Classification Analysis
        snapshot_date = df['InvoiceDate'].max() + pd.DateOffset(days=1)
        rfm = df.groupby('Customer ID').agg({
            'InvoiceDate': lambda date: (snapshot_date - date.max()).days,
            'Invoice': 'nunique',
            'TotalPrice': 'sum'
        }).rename(columns={'InvoiceDate': 'Recency', 'Invoice': 'Frequency', 'TotalPrice': 'Monetary'})
        
        rfm['Churn'] = (rfm['Recency'] > 90).astype(int)
        X = rfm[['Recency', 'Frequency', 'Monetary']]
        y = rfm['Churn']
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42)
        
        # Decision Tree
        dt_model = DecisionTreeClassifier(max_depth=5, random_state=42)
        dt_model.fit(X_train, y_train)
        dt_preds = dt_model.predict(X_test)
        dt_accuracy = accuracy_score(y_test, dt_preds)
        
        # Naive Bayes
        nb_model = GaussianNB()
        nb_model.fit(X_train, y_train)
        nb_preds = nb_model.predict(X_test)
        nb_accuracy = accuracy_score(y_test, nb_preds)
        
        analysis_results['classification'] = {
            'decision_tree_accuracy': f"{dt_accuracy:.2%}",
            'naive_bayes_accuracy': f"{nb_accuracy:.2%}",
            'total_customers': len(rfm),
            'churn_customers': int(rfm['Churn'].sum()),
            'churn_rate': f"{rfm['Churn'].mean():.2%}"
        }
        
        # Clustering Analysis
        X_rfm = rfm[['Recency', 'Frequency', 'Monetary']]
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X_rfm)
        kmeans = KMeans(n_clusters=4, random_state=42, n_init=10)
        rfm['Cluster'] = kmeans.fit_predict(X_scaled)
        
        cluster_analysis = rfm.groupby('Cluster')[['Recency', 'Frequency', 'Monetary']].mean()
        cluster_counts = rfm['Cluster'].value_counts().sort_index()
        
        analysis_results['clustering'] = {
            'cluster_stats': cluster_analysis.round(2).to_dict('index'),
            'cluster_counts': cluster_counts.to_dict()
        }
        
        # Association Rules (simplified)
        try:
            basket_fr = (df[df['Country'] == 'France']
                      .groupby(['Invoice', 'Description'])['Quantity']
                      .sum().unstack().reset_index().fillna(0)
                      .set_index('Invoice'))
            
            def encode_units(x): return 1 if x > 0 else 0
            basket_sets = basket_fr.map(encode_units)
            
            if len(basket_sets) > 0:
                frequent_itemsets = apriori(basket_sets, min_support=0.05, use_colnames=True)
                if len(frequent_itemsets) > 0:
                    rules = association_rules(frequent_itemsets, metric="lift", min_threshold=1)
                    if len(rules) > 0:
                        top_rules = rules.nlargest(5, 'confidence')
                        analysis_results['association_rules'] = {
                            'total_rules': len(rules),
                            'top_rules': []
                        }
                        for _, rule in top_rules.iterrows():
                            analysis_results['association_rules']['top_rules'].append({
                                'antecedents': list(rule['antecedents']),
                                'consequents': list(rule['consequents']),
                                'confidence': f"{rule['confidence']:.2%}",
                                'lift': f"{rule['lift']:.2f}"
                            })
                    else:
                        analysis_results['association_rules'] = {'error': 'No rules found'}
                else:
                    analysis_results['association_rules'] = {'error': 'No frequent itemsets found'}
            else:
                analysis_results['association_rules'] = {'error': 'Insufficient data for France'}
        except Exception as e:
            analysis_results['association_rules'] = {'error': f'Association rules analysis failed: {str(e)}'}
        
        # Generate visualizations
        generate_visualizations(df, rfm)
        
        return True
        
    except Exception as e:
        analysis_results['error'] = str(e)
        return False

def generate_visualizations(df, rfm):
    """Generate all visualization charts"""
    plt.style.use('default')
    
    # Monthly Sales Trend
    monthly_sales = df.set_index('InvoiceDate').resample('ME')['TotalPrice'].sum()
    plt.figure(figsize=(12, 6))
    monthly_sales.plot(kind='line', marker='o', color='#2E8B57')
    plt.title('Monthly Sales Trend', fontsize=16, fontweight='bold')
    plt.ylabel('Total Sales ($)')
    plt.xlabel('Month')
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig('static/monthly_sales.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    # Top Countries
    top_countries = df.groupby('Country')['TotalPrice'].sum().nlargest(10)
    plt.figure(figsize=(12, 8))
    colors = plt.cm.viridis(range(len(top_countries)))
    bars = plt.barh(range(len(top_countries)), top_countries.values, color=colors)
    plt.yticks(range(len(top_countries)), top_countries.index)
    plt.title('Top 10 Countries by Total Sales', fontsize=16, fontweight='bold')
    plt.xlabel('Total Sales ($)')
    plt.gca().invert_yaxis()
    
    # Add value labels on bars
    for i, (bar, value) in enumerate(zip(bars, top_countries.values)):
        plt.text(value + max(top_countries.values) * 0.01, i, f'${value:,.0f}', 
                va='center', fontweight='bold')
    
    plt.tight_layout()
    plt.savefig('static/top_countries.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    # Customer Clusters
    plt.figure(figsize=(10, 8))
    scatter = plt.scatter(rfm['Recency'], rfm['Monetary'], c=rfm['Cluster'], 
                         cmap='viridis', alpha=0.6, s=50)
    plt.colorbar(scatter)
    plt.title('Customer Segments (RFM Analysis)', fontsize=16, fontweight='bold')
    plt.xlabel('Recency (Days since last purchase)')
    plt.ylabel('Monetary (Total spending $)')
    plt.tight_layout()
    plt.savefig('static/customer_clusters.png', dpi=300, bbox_inches='tight')
    plt.close()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/run-analysis', methods=['POST'])
def run_analysis_endpoint():
    success = run_analysis()
    if success:
        return jsonify(analysis_results)
    else:
        return jsonify({'error': 'Analysis failed. Please check if data file exists.'}), 500

@app.route('/get-results')
def get_results():
    return jsonify(analysis_results)

@app.route('/static/<filename>')
def static_files(filename):
    return send_from_directory('static', filename)

if __name__ == '__main__':
    # Create static directory for images
    os.makedirs('static', exist_ok=True)
    
    # Run initial analysis if data exists
    if os.path.exists('data/online_retail_II.xlsx'):
        print("Running initial analysis...")
        run_analysis()
        print("Analysis complete!")
    
    app.run(debug=True, host='0.0.0.0', port=5000)