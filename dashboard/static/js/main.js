/**
 * Early Student Dropout Risk Prediction System - Main JavaScript
 * 
 * Handles:
 * - Charts (attendance, scores)
 * - Interactive UI elements
 * - Form validation
 * - Dynamic filtering
 * - Alerts and notifications
 */

// Utility Functions
const Utils = {
    /**
     * Fetch JSON data from API endpoint
     */
    fetchJSON: async function(url) {
        try {
            const response = await fetch(url);
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            return await response.json();
        } catch (error) {
            console.error('Fetch error:', error);
            return null;
        }
    },

    /**
     * Get color based on risk level
     */
    getRiskColor: function(riskLevel) {
        const colors = {
            'LOW': '#27ae60',
            'MEDIUM': '#f39c12',
            'HIGH': '#E74C3C'
        };
        return colors[riskLevel] || '#95a5a6';
    },

    /**
     * Format percentage value
     */
    formatPercentage: function(value) {
        return (value || 0).toFixed(2) + '%';
    },

    /**
     * Format number with 2 decimal places
     */
    formatNumber: function(value) {
        return (value || 0).toFixed(2);
    },

    /**
     * Show alert message
     */
    showAlert: function(message, type = 'info') {
        const alertDiv = document.createElement('div');
        alertDiv.className = `alert alert-${type}`;
        alertDiv.textContent = message;
        document.body.insertBefore(alertDiv, document.body.firstChild);
        
        setTimeout(() => {
            alertDiv.remove();
        }, 5000);
    }
};

// Chart Utilities
const Charts = {
    /**
     * Draw bar chart using Canvas
     * @param {string} canvasId - Canvas element ID
     * @param {object} data - Chart data
     */
    drawBarChart: function(canvasId, data) {
        const canvas = document.getElementById(canvasId);
        if (!canvas) return;

        const ctx = canvas.getContext('2d');
        const rect = canvas.getBoundingClientRect();
        
        // Set canvas size
        canvas.width = rect.width;
        canvas.height = rect.height;

        const labels = data.labels || [];
        const values = data.values || [];
        const colors = data.colors || ['#2c3e50'];

        if (labels.length === 0) return;

        // Calculate dimensions
        const padding = 40;
        const chartWidth = canvas.width - padding * 2;
        const chartHeight = canvas.height - padding * 2;
        const barWidth = chartWidth / labels.length * 0.8;
        const barSpacing = chartWidth / labels.length;

        // Find max value for scaling
        const maxValue = Math.max(...values, 100);
        const scale = chartHeight / maxValue;

        ctx.font = '12px Arial';
        ctx.fillStyle = '#333';

        // Draw background
        ctx.fillStyle = '#f9f9f9';
        ctx.fillRect(padding, padding, chartWidth, chartHeight);

        // Draw grid lines
        ctx.strokeStyle = '#ddd';
        ctx.lineWidth = 1;
        for (let i = 0; i <= 5; i++) {
            const y = padding + (chartHeight / 5) * i;
            ctx.beginPath();
            ctx.moveTo(padding, y);
            ctx.lineTo(padding + chartWidth, y);
            ctx.stroke();

            const value = (maxValue / 5) * (5 - i);
            ctx.fillStyle = '#666';
            ctx.textAlign = 'right';
            ctx.fillText(value.toFixed(0), padding - 10, y + 4);
        }

        // Draw bars
        labels.forEach((label, i) => {
            const value = values[i] || 0;
            const barHeight = value * scale;
            const x = padding + i * barSpacing + (barSpacing - barWidth) / 2;
            const y = padding + chartHeight - barHeight;

            // Draw bar
            ctx.fillStyle = colors[i % colors.length];
            ctx.fillRect(x, y, barWidth, barHeight);

            // Draw border
            ctx.strokeStyle = '#333';
            ctx.lineWidth = 1;
            ctx.strokeRect(x, y, barWidth, barHeight);

            // Draw value on bar
            ctx.fillStyle = '#333';
            ctx.textAlign = 'center';
            ctx.font = 'bold 11px Arial';
            ctx.fillText(value.toFixed(1), x + barWidth / 2, y - 5);

            // Draw label
            ctx.fillStyle = '#666';
            ctx.font = '11px Arial';
            ctx.save();
            ctx.translate(x + barWidth / 2, padding + chartHeight + 20);
            ctx.rotate(-Math.PI / 6);
            ctx.textAlign = 'right';
            ctx.fillText(label, 0, 0);
            ctx.restore();
        });

        // Draw axes
        ctx.strokeStyle = '#333';
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.moveTo(padding, padding + chartHeight);
        ctx.lineTo(padding + chartWidth, padding + chartHeight);
        ctx.stroke();

        ctx.beginPath();
        ctx.moveTo(padding, padding);
        ctx.lineTo(padding, padding + chartHeight);
        ctx.stroke();
    },

    /**
     * Draw pie chart using Canvas
     */
    drawPieChart: function(canvasId, data) {
        const canvas = document.getElementById(canvasId);
        if (!canvas) return;

        const ctx = canvas.getContext('2d');
        const rect = canvas.getBoundingClientRect();
        
        canvas.width = rect.width;
        canvas.height = rect.height;

        const labels = data.labels || [];
        const values = data.values || [];
        const colors = data.colors || ['#27ae60', '#f39c12', '#E74C3C'];

        if (labels.length === 0) return;

        const centerX = canvas.width / 2;
        const centerY = canvas.height / 2;
        const radius = Math.min(canvas.width, canvas.height) / 2 - 40;

        const total = values.reduce((a, b) => a + b, 0);
        let currentAngle = -Math.PI / 2;

        values.forEach((value, i) => {
            const sliceAngle = (value / total) * 2 * Math.PI;

            // Draw slice
            ctx.beginPath();
            ctx.moveTo(centerX, centerY);
            ctx.arc(centerX, centerY, radius, currentAngle, currentAngle + sliceAngle);
            ctx.closePath();
            ctx.fillStyle = colors[i % colors.length];
            ctx.fill();
            ctx.strokeStyle = '#fff';
            ctx.lineWidth = 2;
            ctx.stroke();

            // Draw label
            const labelAngle = currentAngle + sliceAngle / 2;
            const labelX = centerX + Math.cos(labelAngle) * (radius * 0.65);
            const labelY = centerY + Math.sin(labelAngle) * (radius * 0.65);

            ctx.fillStyle = '#fff';
            ctx.font = 'bold 12px Arial';
            ctx.textAlign = 'center';
            ctx.textBaseline = 'middle';
            const percentage = ((value / total) * 100).toFixed(1);
            ctx.fillText(percentage + '%', labelX, labelY);

            currentAngle += sliceAngle;
        });

        // Draw legend
        let legendY = canvas.height - 30;
        ctx.font = '12px Arial';
        ctx.textAlign = 'left';
        labels.forEach((label, i) => {
            ctx.fillStyle = colors[i % colors.length];
            ctx.fillRect(20, legendY - 10, 12, 12);
            ctx.fillStyle = '#333';
            ctx.fillText(label + ': ' + values[i], 40, legendY);
            legendY -= 20;
        });
    },

    /**
     * Draw line chart (attendance trend)
     */
    drawLineChart: function(canvasId, data) {
        const canvas = document.getElementById(canvasId);
        if (!canvas) return;

        const ctx = canvas.getContext('2d');
        const rect = canvas.getBoundingClientRect();
        
        canvas.width = rect.width;
        canvas.height = rect.height;

        const labels = data.labels || [];
        const values = data.values || [];
        const color = data.color || '#2c3e50';

        if (labels.length === 0) return;

        const padding = 40;
        const chartWidth = canvas.width - padding * 2;
        const chartHeight = canvas.height - padding * 2;
        const pointSpacing = chartWidth / (labels.length - 1 || 1);

        const maxValue = Math.max(...values, 100);
        const scale = chartHeight / maxValue;

        ctx.font = '12px Arial';
        ctx.fillStyle = '#333';

        // Draw background
        ctx.fillStyle = '#f9f9f9';
        ctx.fillRect(padding, padding, chartWidth, chartHeight);

        // Draw grid
        ctx.strokeStyle = '#ddd';
        ctx.lineWidth = 1;
        for (let i = 0; i <= 5; i++) {
            const y = padding + (chartHeight / 5) * i;
            ctx.beginPath();
            ctx.moveTo(padding, y);
            ctx.lineTo(padding + chartWidth, y);
            ctx.stroke();
        }

        // Draw line
        ctx.strokeStyle = color;
        ctx.lineWidth = 2;
        ctx.beginPath();

        values.forEach((value, i) => {
            const x = padding + i * pointSpacing;
            const y = padding + chartHeight - (value * scale);

            if (i === 0) {
                ctx.moveTo(x, y);
            } else {
                ctx.lineTo(x, y);
            }
        });
        ctx.stroke();

        // Draw points
        values.forEach((value, i) => {
            const x = padding + i * pointSpacing;
            const y = padding + chartHeight - (value * scale);

            ctx.fillStyle = color;
            ctx.beginPath();
            ctx.arc(x, y, 4, 0, 2 * Math.PI);
            ctx.fill();

            ctx.fillStyle = '#333';
            ctx.font = '10px Arial';
            ctx.textAlign = 'center';
            ctx.fillText(value.toFixed(1), x, y - 15);
        });

        // Draw axes labels
        ctx.fillStyle = '#666';
        ctx.font = '11px Arial';
        labels.forEach((label, i) => {
            const x = padding + i * pointSpacing;
            ctx.textAlign = 'center';
            ctx.save();
            ctx.translate(x, padding + chartHeight + 20);
            ctx.rotate(-Math.PI / 6);
            ctx.textAlign = 'right';
            ctx.fillText(label, 0, 0);
            ctx.restore();
        });

        // Draw axes
        ctx.strokeStyle = '#333';
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.moveTo(padding, padding + chartHeight);
        ctx.lineTo(padding + chartWidth, padding + chartHeight);
        ctx.stroke();

        ctx.beginPath();
        ctx.moveTo(padding, padding);
        ctx.lineTo(padding, padding + chartHeight);
        ctx.stroke();
    }
};

// Student Dashboard Functions
const StudentDashboard = {
    /**
     * Load and display student chart data
     */
    loadChartData: async function(studentId) {
        const data = await Utils.fetchJSON(`/api/chart-data/${studentId}/`);
        if (!data) return;

        // Draw score chart
        if (data.scores_by_subject) {
            const subjects = Object.keys(data.scores_by_subject);
            const avgScores = subjects.map(subject => {
                const scores = data.scores_by_subject[subject].map(s => s.score);
                return scores.reduce((a, b) => a + b, 0) / scores.length;
            });

            Charts.drawBarChart('scoreChart', {
                labels: subjects,
                values: avgScores,
                colors: ['#3498db', '#9b59b6', '#e67e22', '#1abc9c']
            });
        }

        // Draw attendance chart
        if (data.attendance_by_subject) {
            const subjects = Object.keys(data.attendance_by_subject);
            const percentages = subjects.map(s => data.attendance_by_subject[s]);

            Charts.drawBarChart('attendanceChart', {
                labels: subjects,
                values: percentages,
                colors: ['#27ae60']
            });
        }
    },

    /**
     * Initialize student dashboard
     */
    init: function() {
        const studentId = document.body.dataset.studentId;
        if (studentId) {
            this.loadChartData(studentId);
        }
    }
};

// Teacher Dashboard Functions
const TeacherDashboard = {
    /**
     * Initialize filter functionality
     */
    initFilters: function() {
        const form = document.querySelector('.dashboard-filters form');
        if (form) {
            form.addEventListener('change', () => {
                form.submit();
            });
        }
    },

    /**
     * Draw risk distribution pie chart
     */
    drawRiskDistribution: function(lowCount, mediumCount, highCount) {
        Charts.drawPieChart('riskChart', {
            labels: ['Low Risk', 'Medium Risk', 'High Risk'],
            values: [lowCount, mediumCount, highCount],
            colors: ['#27ae60', '#f39c12', '#e74c3c']
        });
    },

    /**
     * Initialize teacher dashboard
     */
    init: function() {
        this.initFilters();
        
        const lowCount = parseInt(document.body.dataset.lowRisk || 0);
        const mediumCount = parseInt(document.body.dataset.mediumRisk || 0);
        const highCount = parseInt(document.body.dataset.highRisk || 0);
        
        if (lowCount + mediumCount + highCount > 0) {
            this.drawRiskDistribution(lowCount, mediumCount, highCount);
        }
    }
};

// Form Validation
const FormValidator = {
    /**
     * Validate email format
     */
    isValidEmail: function(email) {
        const regex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        return regex.test(email);
    },

    /**
     * Validate password strength
     */
    isStrongPassword: function(password) {
        return password.length >= 8;
    },

    /**
     * Validate student ID format
     */
    isValidStudentId: function(studentId) {
        return studentId.length > 0 && studentId.length <= 20;
    },

    /**
     * Validate form on submit
     */
    validateForm: function(formId) {
        const form = document.getElementById(formId);
        if (!form) return true;

        form.addEventListener('submit', (e) => {
            const inputs = form.querySelectorAll('input[required]');
            let isValid = true;

            inputs.forEach(input => {
                if (input.type === 'email') {
                    if (!this.isValidEmail(input.value)) {
                        input.style.borderColor = '#e74c3c';
                        isValid = false;
                    } else {
                        input.style.borderColor = '#bdc3c7';
                    }
                } else if (input.value.trim() === '') {
                    input.style.borderColor = '#e74c3c';
                    isValid = false;
                } else {
                    input.style.borderColor = '#bdc3c7';
                }
            });

            if (!isValid) {
                e.preventDefault();
                Utils.showAlert('Please fill all required fields correctly', 'error');
            }
        });
    }
};

// Modal Functions
const Modal = {
    /**
     * Open modal
     */
    open: function(modalId) {
        const modal = document.getElementById(modalId);
        if (modal) {
            modal.classList.add('show');
        }
    },

    /**
     * Close modal
     */
    close: function(modalId) {
        const modal = document.getElementById(modalId);
        if (modal) {
            modal.classList.remove('show');
        }
    }
};

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    // Detect page type and initialize
    const pageType = document.body.dataset.pageType;

    if (pageType === 'student-dashboard') {
        StudentDashboard.init();
    } else if (pageType === 'teacher-dashboard') {
        TeacherDashboard.init();
    }

    // Initialize form validation for auth pages
    if (pageType === 'login' || pageType === 'register') {
        FormValidator.validateForm('authForm');
    }

    // Set up modal close buttons
    document.querySelectorAll('.modal-close').forEach(btn => {
        btn.addEventListener('click', (e) => {
            const modal = e.target.closest('.modal');
            if (modal) {
                modal.classList.remove('show');
            }
        });
    });

    // Close modal when clicking outside
    document.querySelectorAll('.modal').forEach(modal => {
        modal.addEventListener('click', (e) => {
            if (e.target === modal) {
                modal.classList.remove('show');
            }
        });
    });
});
