// Retail Analysis Dashboard JavaScript

document.addEventListener('DOMContentLoaded', function() {
    const runAnalysisBtn = document.getElementById('runAnalysisBtn');
    const loadingIndicator = document.getElementById('loadingIndicator');
    const resultsContainer = document.getElementById('resultsContainer');
    
    // Initialize enhanced features
    initializeEnhancedUI();
    
    // Check if analysis results already exist
    checkExistingResults();
    
    // Run Analysis Button Event
    runAnalysisBtn.addEventListener('click', function() {
        runAnalysis();
    });
    
    function checkExistingResults() {
        fetch('/get-results')
            .then(response => response.json())
            .then(data => {
                if (data && Object.keys(data).length > 0 && !data.error) {
                    displayResults(data);
                    runAnalysisBtn.innerHTML = '<i class="fas fa-refresh me-2"></i>Refresh Analysis';
                }
            })
            .catch(error => {
                console.log('No existing results found');
            });
    }
    
    function runAnalysis() {
        // Show loading indicator
        loadingIndicator.style.display = 'block';
        resultsContainer.style.display = 'none';
        runAnalysisBtn.disabled = true;
        runAnalysisBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Running...';
        
        // Scroll to loading indicator
        loadingIndicator.scrollIntoView({ behavior: 'smooth' });
        
        fetch('/run-analysis', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            }
        })
        .then(response => response.json())
        .then(data => {
            // Hide loading indicator
            loadingIndicator.style.display = 'none';
            
            if (data.error) {
                showError(data.error);
            } else {
                displayResults(data);
            }
            
            // Reset button
            runAnalysisBtn.disabled = false;
            runAnalysisBtn.innerHTML = '<i class="fas fa-refresh me-2"></i>Refresh Analysis';
        })
        .catch(error => {
            console.error('Error:', error);
            loadingIndicator.style.display = 'none';
            showError('An error occurred while running the analysis. Please try again.');
            
            // Reset button
            runAnalysisBtn.disabled = false;
            runAnalysisBtn.innerHTML = '<i class="fas fa-play me-2"></i>Run Analysis';
        });
    }
    
    function displayResults(data) {
        // Show results container with animation
        resultsContainer.style.display = 'block';
        resultsContainer.classList.add('fade-in');
        
        // Populate data overview
        if (data.data_info) {
            populateDataOverview(data.data_info);
        }
        
        // Populate EDA charts
        if (data.eda) {
            populateEDACharts();
        }
        
        // Populate classification results
        if (data.classification) {
            populateClassificationResults(data.classification);
        }
        
        // Populate clustering results
        if (data.clustering) {
            populateClusteringResults(data.clustering);
        }
        
        // Populate association rules
        if (data.association_rules) {
            populateAssociationRules(data.association_rules);
        }
        
        // Scroll to results
        setTimeout(() => {
            resultsContainer.scrollIntoView({ behavior: 'smooth' });
        }, 300);
    }
    
    function populateDataOverview(dataInfo) {
        const overviewContainer = document.getElementById('dataOverview');
        
        const overviewItems = [
            {
                icon: 'fas fa-database',
                value: dataInfo.total_records?.toLocaleString() || 'N/A',
                label: 'Total Records'
            },
            {
                icon: 'fas fa-users',
                value: dataInfo.total_customers?.toLocaleString() || 'N/A',
                label: 'Customers'
            },
            {
                icon: 'fas fa-box',
                value: dataInfo.total_products?.toLocaleString() || 'N/A',
                label: 'Products'
            },
            {
                icon: 'fas fa-globe',
                value: dataInfo.total_countries?.toLocaleString() || 'N/A',
                label: 'Countries'
            },
            {
                icon: 'fas fa-calendar',
                value: dataInfo.date_range || 'N/A',
                label: 'Date Range'
            },
            {
                icon: 'fas fa-dollar-sign',
                value: dataInfo.total_revenue || 'N/A',
                label: 'Total Revenue'
            }
        ];
        
        overviewContainer.innerHTML = overviewItems.map(item => `
            <div class="col-lg-2 col-md-4 col-sm-6">
                <div class="overview-card slide-up">
                    <div class="overview-icon">
                        <i class="${item.icon}"></i>
                    </div>
                    <div class="overview-value">${item.value}</div>
                    <div class="overview-label">${item.label}</div>
                </div>
            </div>
        `).join('');
    }
    
    function populateEDACharts() {
        // Add timestamp to prevent caching
        const timestamp = new Date().getTime();
        
        document.getElementById('monthlySalesChart').src = `/static/monthly_sales.png?t=${timestamp}`;
        document.getElementById('topCountriesChart').src = `/static/top_countries.png?t=${timestamp}`;
    }
    
    function populateClassificationResults(classification) {
        document.getElementById('dtAccuracy').textContent = classification.decision_tree_accuracy || 'N/A';
        document.getElementById('nbAccuracy').textContent = classification.naive_bayes_accuracy || 'N/A';
        document.getElementById('totalCustomers').textContent = classification.total_customers?.toLocaleString() || 'N/A';
        document.getElementById('churnCustomers').textContent = classification.churn_customers?.toLocaleString() || 'N/A';
        document.getElementById('churnRate').textContent = classification.churn_rate || 'N/A';
    }
    
    function populateClusteringResults(clustering) {
        // Add timestamp to prevent caching
        const timestamp = new Date().getTime();
        document.getElementById('clusterChart').src = `/static/customer_clusters.png?t=${timestamp}`;
        
        // Populate cluster statistics
        const clusterStatsContainer = document.getElementById('clusterStats');
        
        if (clustering.cluster_stats && clustering.cluster_counts) {
            let statsHTML = '';
            
            Object.keys(clustering.cluster_stats).forEach(clusterId => {
                const stats = clustering.cluster_stats[clusterId];
                const count = clustering.cluster_counts[clusterId] || 0;
                
                statsHTML += `
                    <div class="cluster-item">
                        <div class="cluster-title">Cluster ${clusterId} (${count} customers)</div>
                        <div class="cluster-detail">
                            <span>Avg Recency:</span>
                            <span>${stats.Recency?.toFixed(1) || 'N/A'} days</span>
                        </div>
                        <div class="cluster-detail">
                            <span>Avg Frequency:</span>
                            <span>${stats.Frequency?.toFixed(1) || 'N/A'} orders</span>
                        </div>
                        <div class="cluster-detail">
                            <span>Avg Monetary:</span>
                            <span>$${stats.Monetary?.toFixed(2) || 'N/A'}</span>
                        </div>
                    </div>
                `;
            });
            
            clusterStatsContainer.innerHTML = statsHTML;
        } else {
            clusterStatsContainer.innerHTML = '<p class="text-muted">No cluster data available</p>';
        }
    }
    
    function populateAssociationRules(associationRules) {
        const rulesContainer = document.getElementById('associationRules');
        
        if (associationRules.error) {
            rulesContainer.innerHTML = `
                <div class="alert alert-warning">
                    <i class="fas fa-exclamation-triangle me-2"></i>
                    ${associationRules.error}
                </div>
            `;
            return;
        }
        
        if (associationRules.top_rules && associationRules.top_rules.length > 0) {
            let rulesHTML = `
                <div class="mb-3">
                    <strong>Total Rules Found:</strong> ${associationRules.total_rules || 0}
                </div>
            `;
            
            associationRules.top_rules.forEach((rule, index) => {
                rulesHTML += `
                    <div class="rule-item">
                        <div class="rule-header">
                            Rule ${index + 1}: ${rule.antecedents.join(', ')} → ${rule.consequents.join(', ')}
                        </div>
                        <div class="rule-metrics">
                            <span class="rule-metric">Confidence: ${rule.confidence}</span>
                            <span class="rule-metric">Lift: ${rule.lift}</span>
                        </div>
                    </div>
                `;
            });
            
            rulesContainer.innerHTML = rulesHTML;
        } else {
            rulesContainer.innerHTML = `
                <div class="alert alert-info">
                    <i class="fas fa-info-circle me-2"></i>
                    No association rules found with the current parameters.
                </div>
            `;
        }
    }
    
    function showError(message) {
        const errorHTML = `
            <div class="container">
                <div class="alert alert-danger alert-dismissible fade show" role="alert">
                    <i class="fas fa-exclamation-circle me-2"></i>
                    <strong>Error:</strong> ${message}
                    <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
                </div>
            </div>
        `;
        
        // Insert error message after hero section
        const heroSection = document.querySelector('.hero-section');
        heroSection.insertAdjacentHTML('afterend', errorHTML);
        
        // Auto-dismiss after 10 seconds
        setTimeout(() => {
            const alert = document.querySelector('.alert-danger');
            if (alert) {
                alert.remove();
            }
        }, 10000);
    }
    
    // Add smooth scrolling for better UX
    function addSmoothScrolling() {
        document.querySelectorAll('a[href^="#"]').forEach(anchor => {
            anchor.addEventListener('click', function (e) {
                e.preventDefault();
                const target = document.querySelector(this.getAttribute('href'));
                if (target) {
                    target.scrollIntoView({
                        behavior: 'smooth',
                        block: 'start'
                    });
                }
            });
        });
    }
    
    // Initialize smooth scrolling
    addSmoothScrolling();
    
    // Add loading states to images
    function addImageLoadingStates() {
        const images = document.querySelectorAll('img[id$="Chart"]');
        images.forEach(img => {
            img.addEventListener('load', function() {
                this.style.opacity = '1';
                this.style.transition = 'opacity 0.3s ease';
            });
            
            img.addEventListener('error', function() {
                this.style.display = 'none';
                const placeholder = document.createElement('div');
                placeholder.className = 'text-center text-muted p-4';
                placeholder.innerHTML = '<i class="fas fa-image fa-3x mb-2"></i><br>Chart not available';
                this.parentNode.appendChild(placeholder);
            });
        });
    }
    
    // Initialize image loading states
    addImageLoadingStates();
    
    // Enhanced UI initialization function
    function initializeEnhancedUI() {
        // Add scroll effects to navbar
        window.addEventListener('scroll', function() {
            const navbar = document.querySelector('.navbar');
            if (window.scrollY > 50) {
                navbar.style.background = 'rgba(255, 255, 255, 0.95)';
                navbar.style.backdropFilter = 'blur(20px)';
            } else {
                navbar.style.background = 'rgba(255, 255, 255, 0.25)';
            }
        });
        
        // Add intersection observer for animations
        const observer = new IntersectionObserver((entries) => {
            entries.forEach((entry) => {
                if (entry.isIntersecting) {
                    entry.target.style.opacity = '1';
                    entry.target.style.transform = 'translateY(0)';
                }
            });
        }, { threshold: 0.1 });
        
        // Observe sections for scroll animations
        document.querySelectorAll('section').forEach((section) => {
            section.style.opacity = '0';
            section.style.transform = 'translateY(30px)';
            section.style.transition = 'all 0.6s ease';
            observer.observe(section);
        });
        
        // Add particle effect to hero section
        createParticles();
        
        // Enhanced button interactions
        enhanceButtonInteractions();
    }
    
    function createParticles() {
        const heroSection = document.querySelector('.hero-section');
        const particleCount = 50;
        
        for (let i = 0; i < particleCount; i++) {
            const particle = document.createElement('div');
            particle.style.position = 'absolute';
            particle.style.width = Math.random() * 4 + 1 + 'px';
            particle.style.height = particle.style.width;
            particle.style.background = 'rgba(255, 255, 255, 0.5)';
            particle.style.borderRadius = '50%';
            particle.style.left = Math.random() * 100 + '%';
            particle.style.top = Math.random() * 100 + '%';
            particle.style.animation = `float ${Math.random() * 3 + 2}s ease-in-out infinite`;
            particle.style.animationDelay = Math.random() * 2 + 's';
            heroSection.appendChild(particle);
        }
    }
    
    function enhanceButtonInteractions() {
        const btn = document.getElementById('runAnalysisBtn');
        
        btn.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-5px) scale(1.05)';
        });
        
        btn.addEventListener('mouseleave', function() {
            if (!this.disabled) {
                this.style.transform = 'translateY(0) scale(1)';
            }
        });
        
        // Add ripple effect
        btn.addEventListener('click', function(e) {
            const ripple = document.createElement('span');
            const rect = this.getBoundingClientRect();
            const size = Math.max(rect.width, rect.height);
            const x = e.clientX - rect.left - size / 2;
            const y = e.clientY - rect.top - size / 2;
            
            ripple.style.width = ripple.style.height = size + 'px';
            ripple.style.left = x + 'px';
            ripple.style.top = y + 'px';
            ripple.classList.add('ripple');
            
            this.appendChild(ripple);
            
            setTimeout(() => {
                ripple.remove();
            }, 600);
        });
    }
});