const API_BASE = 'http://localhost:8000/api/v1';
let charts = {};
let studentsCache = [];
let cachedToken = null;

async function authenticateDemoUser() {
    const credentials = { username: 'demo', password: 'demo' };
    try {
        const response = await axios.post(`${API_BASE}/auth/login`, credentials, {
            headers: { 'Content-Type': 'application/json' }
        });
        const token = response?.data?.access_token;
        if (token) {
            localStorage.setItem('access_token', token);
            cachedToken = token;
            return token;
        }
        throw new Error('Authentication response did not return an access token.');
    } catch (error) {
        console.error('Authentication failed:', error);
        throw error;
    }
}

async function ensureAuthenticated() {
    let token = cachedToken || localStorage.getItem('access_token');
    if (!token) {
        token = await authenticateDemoUser();
    }
    cachedToken = token;
    return token;
}

async function apiCall(endpoint, method = 'GET', data = null) {
    try {
        const token = await ensureAuthenticated();
        const headers = { 'Content-Type': 'application/json' };
        if (token) {
            headers.Authorization = `Bearer ${token}`;
        }

        const response = await axios({
            method,
            url: `${API_BASE}${endpoint}`,
            headers,
            data
        });
        return response.data;
    } catch (error) {
        if (error.response && error.response.status === 401) {
            localStorage.removeItem('access_token');
            try {
                const retryToken = await authenticateDemoUser();
                const headers = {
                    'Content-Type': 'application/json',
                    Authorization: `Bearer ${retryToken}`
                };
                const retryResponse = await axios({
                    method,
                    url: `${API_BASE}${endpoint}`,
                    headers,
                    data
                });
                return retryResponse.data;
            } catch (retryError) {
                console.error('Retry authentication failed:', retryError);
            }
        }
        console.error('API Error:', error);
        showError('Failed to fetch data. Ensure the backend is running and accessible.');
        throw error;
    }
}

function setActiveNav(button) {
    document.querySelectorAll('.nav-button').forEach(btn => btn.classList.remove('active'));
    if (button) button.classList.add('active');
}

function hideAllViews() {
    document.querySelectorAll('[id$="-view"]').forEach(view => view.style.display = 'none');
}

function showDashboard(button) {
    hideAllViews();
    document.getElementById('dashboard-view').style.display = 'block';
    setActiveNav(button || document.querySelector('.nav-button'));
    initializeDashboard();
}

function showStudents(button) {
    hideAllViews();
    document.getElementById('students-view').style.display = 'block';
    setActiveNav(button);
    loadStudents();
}

function showTopPerformers(button) {
    hideAllViews();
    document.getElementById('topperformers-view').style.display = 'block';
    setActiveNav(button);
    loadTopPerformers();
}

function showAtRisk(button) {
    hideAllViews();
    document.getElementById('atrisk-view').style.display = 'block';
    setActiveNav(button);
    loadAtRiskStudents();
}

function showTrends(button) {
    hideAllViews();
    document.getElementById('trends-view').style.display = 'block';
    setActiveNav(button);
    loadTrends();
}

function showAnalytics(button) {
    hideAllViews();
    document.getElementById('analytics-view').style.display = 'block';
    setActiveNav(button);
    loadAnalytics();
}

function showError(message) {
    const alert = document.createElement('div');
    alert.className = 'error';
    alert.textContent = message;
    const content = document.getElementById('content');
    content.prepend(alert);
    setTimeout(() => alert.remove(), 6000);
}

function showSuccess(message) {
    const alert = document.createElement('div');
    alert.className = 'success';
    alert.textContent = message;
    const content = document.getElementById('content');
    content.prepend(alert);
    setTimeout(() => alert.remove(), 4000);
}

async function initializeDashboard() {
    try {
        const stats = await apiCall('/dashboard/statistics');
        displayStats(stats);
        await Promise.all([
            loadScoreTrends(),
            loadSubjectPerformance(),
            loadAttendanceChart(),
            loadPerformanceDistribution(),
            loadGradeLevelChart()
        ]);
    } catch (error) {
        console.error('Dashboard init failed:', error);
    }
}

function displayStats(stats) {
    const totalStudents = stats.total_students ?? 0;
    const avgScore = Number.isFinite(stats.average_score) ? stats.average_score : 0;
    const avgGpa = Number.isFinite(stats.average_gpa) ? stats.average_gpa : 0;
    const avgAttendance = Number.isFinite(stats.average_attendance) ? stats.average_attendance : 0;

    document.getElementById('stats-container').innerHTML = `
        <div class="stat-card">
            <div class="stat-label">Students</div>
            <div class="stat-value">${totalStudents}</div>
        </div>
        <div class="stat-card">
            <div class="stat-label">Avg Score</div>
            <div class="stat-value">${avgScore.toFixed(1)}</div>
        </div>
        <div class="stat-card">
            <div class="stat-label">Avg GPA</div>
            <div class="stat-value">${avgGpa.toFixed(2)}</div>
        </div>
        <div class="stat-card">
            <div class="stat-label">Avg Attendance</div>
            <div class="stat-value">${avgAttendance.toFixed(1)}%</div>
        </div>
    `;
}

async function loadScoreTrends() {
    try {
        const trends = await apiCall('/performance/trends/monthly');
        const ctx = document.getElementById('scoreTrendChart');
        if (charts.scoreTrend) charts.scoreTrend.destroy();
        charts.scoreTrend = new Chart(ctx, {
            type: 'line',
            data: {
                labels: trends.map(item => `${item.month} ${item.year}`),
                datasets: [{
                    label: 'Average Score',
                    data: trends.map(item => item.average_score),
                    borderColor: '#4f46e5',
                    backgroundColor: 'rgba(79, 70, 229, 0.14)',
                    tension: 0.35,
                    fill: true,
                    pointRadius: 5,
                    pointBackgroundColor: '#4f46e5'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: { beginAtZero: true, max: 100, title: { display: true, text: 'Score' } },
                    x: { title: { display: true, text: 'Month' } }
                }
            }
        });
    } catch (error) {
        showError('Unable to load score trends.');
    }
}

async function loadSubjectPerformance() {
    try {
        const subjects = await apiCall('/analytics/subject-performance');
        const ctx = document.getElementById('subjectChart');
        if (charts.subject) charts.subject.destroy();
        charts.subject = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: subjects.map(item => item.subject_name),
                datasets: [{
                    label: 'Average Score',
                    data: subjects.map(item => item.average_score),
                    backgroundColor: '#4f46e5',
                    borderColor: '#4338ca',
                    borderWidth: 2
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: { y: { beginAtZero: true, max: 100 } }
            }
        });
    } catch (error) {
        showError('Unable to load subject performance.');
    }
}

async function loadAttendanceChart() {
    try {
        const trends = await apiCall('/analytics/trends/attendance');
        const ctx = document.getElementById('attendanceChart');
        if (charts.attendance) charts.attendance.destroy();
        charts.attendance = new Chart(ctx, {
            type: 'line',
            data: {
                labels: trends.map(item => item.month),
                datasets: [{
                    label: 'Average Attendance',
                    data: trends.map(item => item.avg_attendance),
                    borderColor: '#f59e0b',
                    backgroundColor: 'rgba(245, 158, 11, 0.18)',
                    tension: 0.35,
                    fill: true,
                    pointRadius: 4,
                    pointBackgroundColor: '#f59e0b'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: { y: { beginAtZero: true, max: 100 } }
            }
        });
    } catch (error) {
        showError('Unable to load attendance trends.');
    }
}

async function loadPerformanceDistribution() {
    try {
        const distribution = await apiCall('/analytics/performance-distribution');
        const ctx = document.getElementById('performanceChart');
        if (charts.performance) charts.performance.destroy();
        charts.performance = new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: ['Excellent', 'Good', 'Average', 'Poor'],
                datasets: [{
                    data: [distribution.excellent_80_100, distribution.good_60_79, distribution.average_40_59, distribution.poor_below_40],
                    backgroundColor: ['#16a34a', '#facc15', '#3b82f6', '#ef4444'],
                    borderColor: '#fff',
                    borderWidth: 2
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: { legend: { position: 'bottom' } }
            }
        });
    } catch (error) {
        showError('Unable to load performance distribution.');
    }
}

async function loadGradeLevelChart() {
    try {
        const grades = await apiCall('/analytics/grade-levels');
        const ctx = document.getElementById('gradeChart');
        if (charts.grade) charts.grade.destroy();
        charts.grade = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: grades.map(item => `Grade ${item.grade_level}`),
                datasets: [{
                    label: 'Avg Attendance',
                    data: grades.map(item => item.avg_attendance),
                    backgroundColor: '#0ea5e9',
                    borderColor: '#0369a1',
                    borderWidth: 2
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: { y: { beginAtZero: true, max: 100 } }
            }
        });
    } catch (error) {
        showError('Unable to load grade level chart.');
    }
}

async function loadStudents() {
    try {
        const q = document.getElementById('studentSearch').value.trim().toLowerCase();
        const response = await apiCall('/students?limit=100');
        const students = response.items || [];
        studentsCache = students;

        const filtered = q ? students.filter(student =>
            String(student.student_id).includes(q) ||
            student.name.toLowerCase().includes(q)
        ) : students;

        const container = document.getElementById('studentsTableContainer');
        if (!filtered.length) {
            container.innerHTML = '<p class="loading">No students found. Try a different search query.</p>';
            return;
        }

        let html = '<table><thead><tr><th>ID</th><th>Name</th><th>Grade</th><th>Performance</th><th>GPA</th><th>Actions</th></tr></thead><tbody>';
        filtered.forEach(student => {
            const category = student.performance_category?.toLowerCase() || 'medium';
            html += `
                <tr>
                    <td>${student.student_id}</td>
                    <td>${student.name}</td>
                    <td>${student.grade_level || 'N/A'}</td>
                    <td><span class="badge badge-${category}">${student.performance_category || 'Unknown'}</span></td>
                    <td>${student.gpa_category || 'N/A'}</td>
                    <td><button class="nav-button button-secondary" onclick="viewStudentDetail(${student.student_id})">Details</button></td>
                </tr>`;
        });
        html += '</tbody></table>';
        container.innerHTML = html;
    } catch (error) {
        showError('Unable to load student directory.');
    }
}

async function loadTopPerformers() {
    try {
        const performers = await apiCall('/analytics/top-performers?limit=10');
        const container = document.getElementById('topPerformersTable');
        if (!performers.length) {
            container.innerHTML = '<p class="loading">No top performers available.</p>';
            return;
        }
        let html = '<table><thead><tr><th>Rank</th><th>Name</th><th>Average Score</th></tr></thead><tbody>';
        performers.forEach((student, index) => {
            html += `
                <tr>
                    <td>${index + 1}</td>
                    <td>${student.name}</td>
                    <td>${student.average_score.toFixed(1)}</td>
                </tr>`;
        });
        html += '</tbody></table>';
        container.innerHTML = html;
    } catch (error) {
        showError('Unable to load top performers.');
    }
}

async function loadAtRiskStudents() {
    try {
        const atRisk = await apiCall('/analytics/at-risk-students?threshold=40');
        const container = document.getElementById('atRiskTable');
        if (!atRisk.length) {
            container.innerHTML = '<p class="loading">No at-risk students at this time.</p>';
            return;
        }
        let html = '<table><thead><tr><th>ID</th><th>Name</th><th>Avg Score</th><th>Attendance</th><th>Risk Level</th><th>Actions</th></tr></thead><tbody>';
        atRisk.forEach(student => {
            const severity = student.risk_level === 'Critical' ? 'low' : student.risk_level === 'High' ? 'medium' : 'high';
            html += `
                <tr>
                    <td>${student.student_id}</td>
                    <td>${student.name}</td>
                    <td>${student.average_score.toFixed(1)}</td>
                    <td>${student.attendance_rate.toFixed(1)}%</td>
                    <td><span class="badge badge-${severity}">${student.risk_level}</span></td>
                    <td><button class="nav-button button-secondary" onclick="viewStudentDetail(${student.student_id})">View</button></td>
                </tr>`;
        });
        html += '</tbody></table>';
        container.innerHTML = html;
    } catch (error) {
        showError('Unable to load at-risk students.');
    }
}

async function loadTrends() {
    try {
        const trends = await apiCall('/performance/trends/monthly');
        const ctx = document.getElementById('attendanceTrendChart');
        if (charts.attendanceTrend) charts.attendanceTrend.destroy();
        charts.attendanceTrend = new Chart(ctx, {
            type: 'line',
            data: {
                labels: trends.map(item => `${item.month} ${item.year}`),
                datasets: [{
                    label: 'Avg Score',
                    data: trends.map(item => item.average_score),
                    borderColor: '#4f46e5',
                    backgroundColor: 'rgba(79, 70, 229, 0.15)',
                    tension: 0.35,
                    fill: true,
                    pointRadius: 5,
                    pointBackgroundColor: '#4f46e5'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: { y: { beginAtZero: true, max: 100 } }
            }
        });
    } catch (error) {
        showError('Unable to load trend analysis.');
    }
}

async function loadAnalytics() {
    const gradePromise = apiCall('/analytics/grade-levels').catch(error => {
        showError('Unable to load grade-level analytics.');
        return null;
    });

    const transformationPromise = apiCall('/analytics/data-transformation').catch(error => {
        showError('Unable to load data transformation summary.');
        return null;
    });

    const mlPromise = apiCall('/analytics/ml-clustering').catch(error => {
        showError('Unable to load ML & clustering insights.');
        return null;
    });

    const [grades, transformation, mlClustering] = await Promise.all([
        gradePromise,
        transformationPromise,
        mlPromise
    ]);

    if (grades) {
        renderGradeLevelAnalysis(grades);
    }
    if (transformation) {
        renderTransformationSummary(transformation);
    }
    if (mlClustering) {
        renderMlClusteringSummary(mlClustering);
    }
}

function renderGradeLevelAnalysis(grades) {
    const container = document.getElementById('gradeLevelAnalysis');
    if (!grades.length) {
        container.innerHTML = '<p class="loading">No analytics available.</p>';
        return;
    }
    let html = '<table><thead><tr><th>Grade</th><th>Total Students</th><th>Avg Attendance</th><th>Avg Score</th></tr></thead><tbody>';
    grades.forEach(item => {
        html += `
            <tr>
                <td>${item.grade_level || 'N/A'}</td>
                <td>${item.total_students || 0}</td>
                <td>${item.avg_attendance.toFixed(1)}%</td>
                <td>${item.avg_score.toFixed(1)}</td>
            </tr>`;
    });
    html += '</tbody></table>';
    container.innerHTML = html;
}

function renderTransformationSummary(transformation) {
    const container = document.getElementById('transformationSummary');
    if (!transformation) {
        container.innerHTML = '<p class="loading">No transformation info available.</p>';
        return;
    }

    const perfCategories = transformation.performance_category_counts || {};
    const gpaCategories = transformation.gpa_category_counts || {};

    let html = `
        <div class="table-container">
            <table>
                <tbody>
                    <tr><th>Total Records</th><td>${transformation.total_records}</td></tr>
                    <tr><th>Total Columns</th><td>${transformation.total_columns}</td></tr>
                    <tr><th>Missing Values</th><td>${Object.entries(transformation.missing_values || {}).length}</td></tr>
                </tbody>
            </table>
        </div>
        <h3>Performance Category Counts</h3>
        <div class="table-container">
            <table>
                <thead><tr><th>Category</th><th>Count</th></tr></thead><tbody>`;
    Object.entries(perfCategories).forEach(([category, count]) => {
        html += `<tr><td>${category}</td><td>${count}</td></tr>`;
    });
    html += '</tbody></table></div>';

    html += `
        <h3>GPA Category Counts</h3>
        <div class="table-container">
            <table>
                <thead><tr><th>Category</th><th>Count</th></tr></thead><tbody>`;
    Object.entries(gpaCategories).forEach(([category, count]) => {
        html += `<tr><td>${category}</td><td>${count}</td></tr>`;
    });
    html += '</tbody></table></div>';

    container.innerHTML = html;
}

function renderMlClusteringSummary(result) {
    const container = document.getElementById('mlClusteringSummary');
    if (!result) {
        container.innerHTML = '<p class="loading">No ML insights available.</p>';
        return;
    }

    const clusterAnalysis = result.cluster_analysis || {};
    const predictionSummary = result.prediction_summary || {};

    let html = '<h3>Cluster Analysis</h3>';
    if (Object.keys(clusterAnalysis).length) {
        html += '<div class="table-container"><table><thead><tr><th>Cluster</th><th>Size</th><th>Avg Score</th><th>Avg Attendance</th><th>Avg Study Hours</th></tr></thead><tbody>';
        Object.entries(clusterAnalysis).forEach(([cluster, values]) => {
            html += `
                <tr>
                    <td>${cluster}</td>
                    <td>${values.size}</td>
                    <td>${values.avg_score?.toFixed(1) ?? 'N/A'}</td>
                    <td>${values.avg_attendance?.toFixed(1) ?? 'N/A'}</td>
                    <td>${values.avg_study_hours?.toFixed(1) ?? 'N/A'}</td>
                </tr>`;
        });
        html += '</tbody></table></div>';
    } else {
        html += '<p>No cluster data available.</p>';
    }

    const predictions = predictionSummary.success_rates || {};
    html += '<h3>Prediction Summary</h3>';
    html += '<div class="table-container"><table><thead><tr><th>Metric</th><th>Value</th></tr></thead><tbody>';
    html += `<tr><td>Model Accuracy</td><td>${predictionSummary.model_accuracy?.toFixed(2) ?? 'N/A'}</td></tr>`;
    html += `<tr><td>High Success</td><td>${predictions.high_success ?? 0}</td></tr>`;
    html += `<tr><td>Medium Success</td><td>${predictions.medium_success ?? 0}</td></tr>`;
    html += `<tr><td>Low Success</td><td>${predictions.low_success ?? 0}</td></tr>`;
    html += '</tbody></table></div>';

    if (predictionSummary.feature_importance) {
        html += '<h4>Feature Importance</h4><div class="table-container"><table><thead><tr><th>Feature</th><th>Importance</th></tr></thead><tbody>';
        Object.entries(predictionSummary.feature_importance).forEach(([feature, importance]) => {
            html += `<tr><td>${feature}</td><td>${importance.toFixed(3)}</td></tr>`;
        });
        html += '</tbody></table></div>';
    }

    container.innerHTML = html;
}

async function viewStudentDetail(studentId) {
    try {
        const student = await apiCall(`/students/${studentId}`);
        const scores = await apiCall(`/students/${studentId}/scores`);
        const attendance = await apiCall(`/students/${studentId}/attendance`);
        const content = document.getElementById('detailModalBody');
        let html = `
            <h3>${student.name}</h3>
            <p><strong>Grade Level:</strong> ${student.grade_level || 'N/A'}</p>
            <p><strong>Age:</strong> ${student.age || 'N/A'}</p>
            <p><strong>Performance:</strong> <span class="badge badge-${(student.performance_category || 'medium').toLowerCase()}">${student.performance_category || 'N/A'}</span></p>
            <p><strong>GPA Category:</strong> ${student.gpa_category || 'N/A'}</p>
            <h4>Scores</h4>
            <div class="table-container"><table><thead><tr><th>Subject ID</th><th>Score</th><th>Date</th></tr></thead><tbody>`;
        scores.forEach(score => {
            html += `
                <tr>
                    <td>${score.subject_id}</td>
                    <td>${score.score}</td>
                    <td>${score.date}</td>
                </tr>`;
        });
        html += '</tbody></table></div><h4>Attendance</h4><div class="table-container"><table><thead><tr><th>Date</th><th>Rate</th><th>Participation</th><th>Completion</th><th>Library Visits</th></tr></thead><tbody>';
        attendance.forEach(att => {
            html += `
                <tr>
                    <td>${att.date}</td>
                    <td>${att.attendance_rate}%</td>
                    <td>${att.class_participation ?? 'N/A'}</td>
                    <td>${att.assignment_completion_rate ?? 'N/A'}</td>
                    <td>${att.library_visits_per_month ?? 'N/A'}</td>
                </tr>`;
        });
        html += '</tbody></table></div>';
        content.innerHTML = html;
        openModal();
    } catch (error) {
        showError('Unable to load student details.');
    }
}

function openModal() {
    document.getElementById('detailModal').classList.add('open');
}

function closeModal() {
    document.getElementById('detailModal').classList.remove('open');
}

window.onclick = function(event) {
    const modal = document.getElementById('detailModal');
    if (event.target === modal) {
        closeModal();
    }
};

document.addEventListener('DOMContentLoaded', async () => {
    try {
        await ensureAuthenticated();
    } catch (error) {
        showError('Unable to authenticate with demo credentials. Please ensure backend is running.');
        console.error('Startup auth failed:', error);
    }

    document.getElementById('studentSearch').addEventListener('input', () => {
        loadStudents();
    });
    showDashboard();
});
