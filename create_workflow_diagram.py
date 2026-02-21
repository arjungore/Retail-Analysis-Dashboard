"""
Workflow Diagram Generator for Retail Analysis Project
Creates a visual flowchart showing the complete data pipeline
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, ConnectionPatch
import numpy as np

def create_workflow_diagram():
    # Create figure and axis
    fig, ax = plt.subplots(1, 1, figsize=(16, 12))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis('off')
    
    # Define colors
    colors = {
        'input': '#FF6B6B',      # Red for input
        'process': '#4ECDC4',    # Teal for processing
        'analysis': '#45B7D1',   # Blue for analysis
        'model': '#96CEB4',      # Green for models
        'output': '#FFEAA7',     # Yellow for output
        'arrow': '#2C3E50'       # Dark blue for arrows
    }
    
    # Helper function to create rounded rectangle
    def create_box(x, y, width, height, text, color, fontsize=10):
        box = FancyBboxPatch(
            (x - width/2, y - height/2), width, height,
            boxstyle="round,pad=0.1",
            facecolor=color,
            edgecolor='black',
            linewidth=2
        )
        ax.add_patch(box)
        ax.text(x, y, text, ha='center', va='center', fontsize=fontsize, 
                fontweight='bold', wrap=True)
        return (x, y)
    
    # Helper function to create arrow
    def create_arrow(start, end, color='#2C3E50'):
        arrow = ConnectionPatch(start, end, "data", "data",
                              arrowstyle="->", shrinkA=5, shrinkB=5,
                              mutation_scale=20, fc=color, ec=color, linewidth=2)
        ax.add_patch(arrow)
    
    # Title
    ax.text(5, 9.5, 'RETAIL ANALYTICS PROJECT WORKFLOW', 
            ha='center', va='center', fontsize=18, fontweight='bold')
    
    # Layer 1: Data Input
    input_box = create_box(1.5, 8.5, 2.5, 0.8, 'Raw Transaction Data\n(Excel/CSV)', colors['input'], 11)
    
    # Layer 2: Data Preprocessing
    preprocess_box = create_box(1.5, 7, 2.5, 0.8, 'Data Preprocessing\n• Clean missing values\n• Filter cancelled orders\n• Date conversion', colors['process'], 9)
    
    # Layer 3: Feature Engineering
    rfm_box = create_box(1.5, 5.5, 2.5, 0.8, 'RFM Feature Engineering\n• Recency calculation\n• Frequency aggregation\n• Monetary totals', colors['process'], 9)
    
    # Layer 4: Analysis Branches
    eda_box = create_box(0.5, 4, 1.8, 0.7, 'Exploratory\nData Analysis\n(EDA)', colors['analysis'], 9)
    segment_box = create_box(2.5, 4, 1.8, 0.7, 'Customer\nSegmentation\n(RFM)', colors['analysis'], 9)
    
    # Layer 5: Machine Learning Models
    dt_box = create_box(4.5, 6.5, 1.8, 0.7, 'Decision Tree\nClassifier', colors['model'], 9)
    nb_box = create_box(4.5, 5.5, 1.8, 0.7, 'Naïve Bayes\nClassifier', colors['model'], 9)
    kmeans_box = create_box(4.5, 4.5, 1.8, 0.7, 'K-Means\nClustering', colors['model'], 9)
    apriori_box = create_box(4.5, 3.5, 1.8, 0.7, 'Apriori Algorithm\n(Association Rules)', colors['model'], 9)
    
    # Layer 6: Results & Visualization
    viz_box = create_box(7, 6, 2, 0.8, 'Visualization Generation\n• Plots & Charts\n• Confusion Matrices\n• Cluster Profiles', colors['analysis'], 9)
    
    results_box = create_box(7, 4.5, 2, 0.8, 'Analysis Results\n• Model Metrics\n• Cluster Statistics\n• Association Rules', colors['analysis'], 9)
    
    # Layer 7: Dashboard
    dashboard_box = create_box(8.5, 2.5, 2.5, 0.8, 'Flask Web Dashboard\n• Interactive UI\n• Real-time Results\n• Business Insights', colors['output'], 10)
    
    # Layer 8: Business Impact
    impact_box = create_box(5, 1, 4, 0.8, 'Business Impact\n• Customer Targeting • Cross-sell Opportunities • Retention Strategies', colors['output'], 10)
    
    # Create arrows - Main flow
    create_arrow((1.5, 8.1), (1.5, 7.4))  # Input to Preprocessing
    create_arrow((1.5, 6.6), (1.5, 5.9))  # Preprocessing to RFM
    
    # RFM to analysis branches
    create_arrow((1.5, 5.1), (0.5, 4.4))  # RFM to EDA
    create_arrow((1.5, 5.1), (2.5, 4.4))  # RFM to Segmentation
    
    # Segmentation to models
    create_arrow((3.4, 4), (4.5, 6.1))   # To Decision Tree
    create_arrow((3.4, 4), (4.5, 5.5))   # To Naïve Bayes
    create_arrow((3.4, 4), (4.5, 4.5))   # To K-Means
    create_arrow((3.4, 4), (4.5, 3.9))   # To Apriori
    
    # Models to visualization
    create_arrow((5.4, 6.5), (6.5, 6.2))  # Decision Tree to Viz
    create_arrow((5.4, 5.5), (6.5, 6.0))  # Naïve Bayes to Viz
    create_arrow((5.4, 4.5), (6.5, 5.8))  # K-Means to Viz
    create_arrow((5.4, 3.5), (6.5, 4.8))  # Apriori to Results
    
    # Viz and Results to Dashboard
    create_arrow((7, 5.6), (8, 3.1))      # Viz to Dashboard
    create_arrow((7, 4.1), (8, 2.9))      # Results to Dashboard
    
    # Dashboard to Business Impact
    create_arrow((8.5, 2.1), (6.5, 1.4))  # Dashboard to Impact
    
    # EDA to Viz (additional connection)
    create_arrow((1.3, 4), (6.2, 5.8))    # EDA to Viz
    
    # Add legend
    legend_elements = [
        mpatches.Rectangle((0, 0), 1, 1, facecolor=colors['input'], label='Data Input'),
        mpatches.Rectangle((0, 0), 1, 1, facecolor=colors['process'], label='Data Processing'),
        mpatches.Rectangle((0, 0), 1, 1, facecolor=colors['analysis'], label='Analysis'),
        mpatches.Rectangle((0, 0), 1, 1, facecolor=colors['model'], label='ML Models'),
        mpatches.Rectangle((0, 0), 1, 1, facecolor=colors['output'], label='Output/Impact')
    ]
    
    ax.legend(handles=legend_elements, loc='upper right', bbox_to_anchor=(0.98, 0.98))
    
    # Add technical details box
    tech_text = """
    TECHNICAL STACK:
    • Python 3.12
    • pandas, numpy
    • scikit-learn
    • mlxtend (Apriori)
    • matplotlib, seaborn
    • Flask + Bootstrap
    """
    
    ax.text(0.5, 2.5, tech_text, fontsize=8, bbox=dict(boxstyle="round,pad=0.3", 
            facecolor='lightgray', alpha=0.7), verticalalignment='top')
    
    # Save the diagram
    plt.tight_layout()
    plt.savefig('images/workflow_diagram.png', dpi=300, bbox_inches='tight', 
                facecolor='white', edgecolor='none')
    plt.savefig('images/workflow_diagram.pdf', bbox_inches='tight', 
                facecolor='white', edgecolor='none')
    
    print("✅ Workflow diagram saved as:")
    print("   - images/workflow_diagram.png (high-resolution)")
    print("   - images/workflow_diagram.pdf (vector format)")
    
    plt.show()

if __name__ == "__main__":
    create_workflow_diagram()