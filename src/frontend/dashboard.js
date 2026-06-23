// Dashboard JavaScript
const API_BASE = 'http://localhost:8000/api/v1';

let charts = {};

// Utility function for API calls
async function apiCall(endpoint, method = 'GET', data = null) {
    try {
        const config = {
            method,
            url: `${API_BASE}${endpoint}`,
            headers: {
                'Content-Type': 'application/json'
            }
        };
        if (data) config.data = data;
        
        const response = await axios(config);
        return response.data;
    } catch (error) {
        console.error('API Error:', error);
        showError('Failed to fetch data. Make sure the backend API is running on port 8000.');
        throw error;
    }
}

// Show/Hide functions
function showDashboard() {
    hideAllViews();
    document.getElementById('dashboard-view').style.display = 'block';
    initializeDashboard();
}

function showStudents() {
    hideAllViews();
    document.getElementById('students-view').style.display = 'block';
    loadStudents();
}

function showTopPerformers() {
    hideAllViews();
    document.getElementById('topperformers-view').style.display = 'block';
    loadTopPerformers();
}

function showAtRisk() {
    hideAllViews();
    document.getElementById('atrisk-view').style.display = 'block';
    loadAtRiskStudents();
}

function showTrends() {
    hideAllViews();
    document.getElementById('trends-view').style.display = 'block';
    loadTrends();
}

function showAnalytics() {
    hideAllViews();
    document.getElementById('analytics-view').style.display = 'block';
    loadAnalytics();
}

function hideAllViews() {
    const views = document.querySelectorAll('[id$="-view"]');
    views.forEach(view => view.style.display = 'none');
}

function showError(message) {
    const errorDiv = document.createElement('div');
    errorDiv.className = 'error';
    errorDiv.textContent = message;
    document.getElementById('content').insertBefore(errorDiv, document.getElementById('content').firstChild);
    setTimeout(() => errorDiv.remove(), 5000);
}

function showSuccess(message) {
    const successDiv = document.createElement('div');
    successDiv.className = 'success';
    successDiv.textContent = message;
    document.getElementById('content').insertBefore(successDiv, document.getElementById('content').firstChild);
    setTimeout(() => successDiv.remove(), 3000);
}

// Initialize Dashboard
async function initializeDashboard() {
    try {
        // Load statistics
        const stats = await apiCall('/statistics');
        displayStats(stats);
        
        // Load charts
        await loadScoreTrends();
        await loadSubjectPerformance();
        await loadAttendanceChart();
        await loadPerformanceDistribution();
        await loadGradeLevelChart();
    } catch (error) {
        console.error('Dashboard initialization failed:', error);
    }
}

function displayStats(stats) {
    const container = document.getElementById('stats-container');
    container.innerHTML = `
        <div class="stat-card">
            <div class="stat-label">Total Students</div>
            <div class="stat-value">${stats.students}</div>
        </div>
        <div class="stat-card">
            <div class="stat-label">Average Score</div>
            <div class="stat-value">${stats.average_score.toFixed(1)}</div>
        </div>
        <div class="stat-card">
            <div class="stat-label">Average GPA</div>
            <div class="stat-value">${stats.average_gpa.toFixed(2)}</div>
        </div>
        <div class="stat-card">
            <div class="stat-label">Avg Attendance</div>
            <div class="stat-value">${stats.average_attendance.toFixed(1)}%</div>
        </div>
    `;
}

// Chart Functions
async function loadScoreTrends() {
    try {
        const trends = await apiCall('/trends/scores');
        const ctx = document.getElementById('scoreTrendChart');
        
        if (charts.scoreTrend) charts.scoreTrend.destroy();
        
        charts.scoreTrend = new Chart(ctx, {
            type: 'line',
            data: {
                labels: trends.map(t => t.month),
                datasets: [{
                    label: 'Average Score',
                    data: trends.map(t => t.average_score),
                    borderColor: '#667eea',
                    backgroundColor: 'rgba(102, 126, 234, 0.1)',
                    tension: 0.4,
                    fill: true,
                    pointRadius: 6,
                    pointBackgroundColor: '#667eea',
                    pointBorderColor: '#fff',
                    pointBorderWidth: 2
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: true,
                        labels: { font: { size: 12 } }
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        max: 100,
                        title: { display: true, text: 'Score' }
                    }
                }
            }
        });
    } catch (error) {
        console.error('Error loading score trends:', error);
    }
}

async function loadSubjectPerformance() {
    try {
        const subjects = await apiCall('/subjects');
        const ctx = document.getElementById('subjectChart');
        
        if (charts.subject) charts.subject.destroy();
        
        charts.subject = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: subjects.map(s => s.subject_name),
                datasets: [{
                    label: 'Average Score',
                    data: subjects.map(s => s.average_score),
                    backgroundColor: '#667eea',
                    borderColor: '#764ba2',
                    borderWidth: 2
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                indexAxis: 'y',
                plugins: {
                    legend: { display: true }
                },
                scales: {
                    x: {
                        beginAtZero: true,
                        max: 100
                    }
                }
            }
        });
    } catch (error) {
        console.error('Error loading subject performance:', error);
    }
}

async function loadAttendanceChart() {
    try {
        const trends = await apiCall('/trends/attendance');
        const ctx = document.getElementById('attendanceChart');
        
        if (charts.attendance) charts.attendance.destroy();
        
        charts.attendance = new Chart(ctx, {
            type: 'line',
            data: {
                labels: trends.map(t => t.month),
                datasets: [{
                    label: 'Average Attendance %',
                    data: trends.map(t => t.avg_attendance),
                    borderColor: '#f18f01',
                    backgroundColor: 'rgba(241, 143, 1, 0.1)',
                    tension: 0.4,
                    fill: true,
                    pointRadius: 5,
                    pointBackgroundColor: '#f18f01'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: {
                        beginAtZero: true,
                        max: 100
                    }
                }
            }
        });
    } catch (error) {
        console.error('Error loading attendance chart:', error);
    }
}

async function loadPerformanceDistribution() {
    try {
        // This would need a dedicated endpoint - using mock data for now
        const ctx = document.getElementById('performanceChart');
        
        if (charts.performance) charts.performance.destroy();
        
        charts.performance = new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: ['High', 'Medium', 'Low'],
                datasets: [{
                    data: [35, 45, 20],
                    backgroundColor: ['#06A77D', '#FFB703', '#FB5607'],
                    borderColor: '#fff',
                    borderWidth: 2
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'bottom'
                    }
                }
            }
        });
    } catch (error) {
        console.error('Error loading performance distribution:', error);
    }
}

async function loadGradeLevelChart() {
    try {
        const grades = await apiCall('/grade-levels');
        const ctx = document.getElementById('gradeChart');
        
        if (charts.grade) charts.grade.destroy();
        
        charts.grade = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: grades.map(g => `Grade ${g.grade_level}`),
                datasets: [{
                    label: 'Average GPA',
                    data: grades.map(g => g.avg_gpa),
                    backgroundColor: '#667eea',
                    borderColor: '#764ba2',
                    borderWidth: 2
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: {
                        beginAtZero: true,
                        max: 4
                    }
                }
            }
        });
    } catch (error) {
        console.error('Error loading grade level chart:', error);
    }
}

// Load Students
async function loadStudents() {
    try {
        const students = await apiCall('/students?limit=50');
        const container = document.getElementById('studentsTableContainer');
        
        let html = '<table>';
        html += '<thead><tr><th>ID</th><th>Name</th><th>Grade</th><th>Performance</th><th>Avg Score</th><th>GPA</th></tr></thead>';
        html += '<tbody>';
        
        students.students.forEach(student => {
            const performanceBadge = `<span class="badge badge-${student.performance_category?.toLowerCase() || 'medium'}">${student.performance_category || 'N/A'}</span>`;
            html += `
                <tr onclick="viewStudentDetail(${student.student_id})">
                    <td>${student.student_id}</td>
                    <td>${student.name}</td>
                    <td>${student.grade_level}</td>
                    <td>${performanceBadge}</td>
                    <td>${student.avg_score?.toFixed(1) || 'N/A'}</td>
                    <td>${student.avg_gpa?.toFixed(2) || 'N/A'}</td>
                </tr>
            `;
        });
        
        html += '</tbody></table>';
        container.innerHTML = html;
    } catch (error) {
        console.error('Error loading students:', error);
    }
}

// Load Top Performers
async function loadTopPerformers() {
    try {
        const performers = await apiCall('/top-performers?limit=10');
        
        const container = document.getElementById('topPerformersTable');
        let html = '<table>';
        html += '<thead><tr><th>Rank</th><th>Name</th><th>Grade</th><th>Avg Score</th><th>GPA</th></tr></thead>';
        html += '<tbody>';
        
        performers.forEach((student, index) => {
            html += `
                <tr>
                    <td>${index + 1}. 🏅</td>
                    <td>${student.name}</td>
                    <td>${student.grade_level}</td>
                    <td>${student.average_score?.toFixed(1) || 'N/A'}</td>
                    <td>${student.gpa?.toFixed(2) || 'N/A'}</td>
                </tr>
            `;
        });
        
        html += '</tbody></table>';
        container.innerHTML = html;
    } catch (error) {
        console.error('Error loading top performers:', error);
    }
}

// Load At-Risk Students
async function loadAtRiskStudents() {
    try {
        const atRisk = await apiCall('/at-risk-students?limit=20');
        
        const container = document.getElementById('atRiskTable');
        let html = '<table>';
        html += '<thead><tr><th>ID</th><th>Name</th><th>Grade</th><th>Avg Score</th><th>Attendance</th><th>Action</th></tr></thead>';
        html += '<tbody>';
        
        atRisk.forEach(student => {
            html += `
                <tr>
                    <td>${student.student_id}</td>
                    <td>${student.name}</td>
                    <td>${student.grade_level}</td>
                    <td><span class="badge badge-low">${student.average_score?.toFixed(1) || 'N/A'}</span></td>
                    <td>${student.avg_attendance?.toFixed(1) || 'N/A'}%</td>
                    <td><button onclick="viewStudentDetail(${student.student_id})">View</button></td>
                </tr>
            `;
        });
        
        html += '</tbody></table>';
        container.innerHTML = html;
    } catch (error) {
        console.error('Error loading at-risk students:', error);
    }
}

// Load Trends
async function loadTrends() {
    try {
        const trends = await apiCall('/trends/attendance');
        const ctx = document.getElementById('attendanceTrendChart');
        
        if (charts.attendanceTrend) charts.attendanceTrend.destroy();
        
        charts.attendanceTrend = new Chart(ctx, {
            type: 'line',
            data: {
                labels: trends.map(t => t.month),
                datasets: [
                    {
                        label: 'Average',
                        data: trends.map(t => t.avg_attendance),
                        borderColor: '#667eea',
                        backgroundColor: 'rgba(102, 126, 234, 0.1)'
                    },
                    {
                        label: 'Min-Max Range',
                        data: trends.map(t => (t.max_attendance + t.min_attendance) / 2),
                        borderColor: '#f18f01',
                        backgroundColor: 'rgba(241, 143, 1, 0.1)',
                        borderDash: [5, 5]
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: {
                        beginAtZero: true,
                        max: 100
                    }
                }
            }
        });
    } catch (error) {
        console.error('Error loading trends:', error);
    }
}

// Load Analytics
async function loadAnalytics() {
    try {
        const grades = await apiCall('/grade-levels');
        
        const container = document.getElementById('gradeLevelAnalysis');
        let html = '<table>';
        html += '<thead><tr><th>Grade Level</th><th>Total Students</th><th>Avg Score</th><th>Avg GPA</th><th>Avg Attendance</th></tr></thead>';
        html += '<tbody>';
        
        grades.forEach(grade => {
            html += `
                <tr>
                    <td>Grade ${grade.grade_level}</td>
                    <td>${grade.total_students}</td>
                    <td>${grade.avg_score?.toFixed(1) || 'N/A'}</td>
                    <td>${grade.avg_gpa?.toFixed(2) || 'N/A'}</td>
                    <td>${grade.avg_attendance?.toFixed(1) || 'N/A'}%</td>
                </tr>
            `;
        });
        
        html += '</tbody></table>';
        container.innerHTML = html;
    } catch (error) {
        console.error('Error loading analytics:', error);
    }
}

// View Student Detail
async function viewStudentDetail(studentId) {
    try {
        const student = await apiCall(`/students/${studentId}`);
        
        let html = `
            <h3>${student.student.name}</h3>
            <p><strong>Grade Level:</strong> ${student.student.grade_level}</p>
            <p><strong>Age:</strong> ${student.student.age}</p>
            <p><strong>Performance Category:</strong> <span class="badge badge-${student.student.performance_category?.toLowerCase()}">${student.student.performance_category}</span></p>
            
            <h4>Subject Scores</h4>
            <table>
                <thead><tr><th>Subject</th><th>Average Score</th><th>Assessments</th></tr></thead>
                <tbody>
        `;
        
        student.scores.forEach(score => {
            html += `
                <tr>
                    <td>${score.subject_name}</td>
                    <td>${score.average_score}</td>
                    <td>${score.assessments}</td>
                </tr>
            `;
        });
        
        html += '</tbody></table>';
        
        alert(html.replace(/<[^>]*>/g, '\n'));
    } catch (error) {
        console.error('Error loading student detail:', error);
    }
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    showDashboard();
});
