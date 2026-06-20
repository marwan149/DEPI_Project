"""
Flask Backend API
REST API for serving student performance data to the frontend
"""

from flask import Flask, jsonify, request, send_file
from flask_cors import CORS
import sqlite3
import pandas as pd
import json
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

# Database path
DB_PATH = r'D:\Project\database\student_performance.db'


def get_db_connection():
    """Create database connection"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def dict_from_row(row):
    """Convert sqlite3.Row to dict"""
    if row is None:
        return None
    return dict(row)


# ========== HEALTH & STATUS ENDPOINTS ==========

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'message': 'Student Performance Dashboard API is running'
    })


@app.route('/api/statistics', methods=['GET'])
def get_statistics():
    """Get overall statistics"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT COUNT(*) FROM students')
        student_count = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM scores')
        score_count = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM subjects')
        subject_count = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM attendance')
        attendance_count = cursor.fetchone()[0]
        
        cursor.execute('SELECT AVG(average_score) FROM performance_summary')
        avg_score = cursor.fetchone()[0]
        
        cursor.execute('SELECT AVG(gpa) FROM performance_summary')
        avg_gpa = cursor.fetchone()[0]
        
        cursor.execute('SELECT AVG(attendance_rate) FROM attendance')
        avg_attendance = cursor.fetchone()[0]
        
        conn.close()
        
        return jsonify({
            'students': student_count,
            'scores': score_count,
            'subjects': subject_count,
            'attendance_records': attendance_count,
            'average_score': round(avg_score, 2) if avg_score else 0,
            'average_gpa': round(avg_gpa, 2) if avg_gpa else 0,
            'average_attendance': round(avg_attendance, 2) if avg_attendance else 0
        })
    except Exception as e:
        logger.error(f"Error getting statistics: {e}")
        return jsonify({'error': str(e)}), 500


# ========== STUDENT ENDPOINTS ==========

@app.route('/api/students', methods=['GET'])
def get_students():
    """Get all students with filters"""
    try:
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 20, type=int)
        offset = (page - 1) * limit
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Get total count
        cursor.execute('SELECT COUNT(*) FROM students')
        total = cursor.fetchone()[0]
        
        # Get paginated results
        query = '''
            SELECT s.*, 
                   ROUND(AVG(ps.average_score), 2) as avg_score,
                   ROUND(AVG(ps.gpa), 2) as avg_gpa
            FROM students s
            LEFT JOIN performance_summary ps ON s.student_id = ps.student_id
            GROUP BY s.student_id
            LIMIT ? OFFSET ?
        '''
        cursor.execute(query, (limit, offset))
        students = [dict(row) for row in cursor.fetchall()]
        
        conn.close()
        
        return jsonify({
            'students': students,
            'total': total,
            'page': page,
            'limit': limit,
            'pages': (total + limit - 1) // limit
        })
    except Exception as e:
        logger.error(f"Error getting students: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/students/<int:student_id>', methods=['GET'])
def get_student_detail(student_id):
    """Get detailed information for a specific student"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Get student info
        cursor.execute('SELECT * FROM students WHERE student_id = ?', (student_id,))
        student = dict(cursor.fetchone() or {})
        
        if not student:
            conn.close()
            return jsonify({'error': 'Student not found'}), 404
        
        # Get scores
        cursor.execute('''
            SELECT subj.subject_name, ROUND(AVG(sc.score), 2) as average_score,
                   COUNT(sc.score) as assessments
            FROM scores sc
            JOIN subjects subj ON sc.subject_id = subj.subject_id
            WHERE sc.student_id = ?
            GROUP BY subj.subject_name
        ''', (student_id,))
        scores = [dict(row) for row in cursor.fetchall()]
        
        # Get recent performance
        cursor.execute('''
            SELECT month, ROUND(average_score, 2) as average_score,
                   ROUND(gpa, 2) as gpa, performance_level
            FROM performance_summary
            WHERE student_id = ?
            ORDER BY month DESC LIMIT 12
        ''', (student_id,))
        performance = [dict(row) for row in cursor.fetchall()]
        
        # Get attendance
        cursor.execute('''
            SELECT month, ROUND(attendance_rate, 2) as attendance_rate,
                   ROUND(class_participation, 2) as participation,
                   ROUND(assignment_completion_rate, 2) as assignment_completion
            FROM attendance
            WHERE student_id = ?
            ORDER BY month DESC LIMIT 12
        ''', (student_id,))
        attendance = [dict(row) for row in cursor.fetchall()]
        
        conn.close()
        
        return jsonify({
            'student': student,
            'scores': scores,
            'performance_history': performance,
            'attendance_history': attendance
        })
    except Exception as e:
        logger.error(f"Error getting student detail: {e}")
        return jsonify({'error': str(e)}), 500


# ========== TOP PERFORMERS ENDPOINTS ==========

@app.route('/api/top-performers', methods=['GET'])
def get_top_performers():
    """Get top performing students"""
    try:
        limit = request.args.get('limit', 10, type=int)
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT s.student_id, s.name, s.grade_level, s.performance_category,
                   ROUND(AVG(ps.average_score), 2) as average_score,
                   ROUND(AVG(ps.gpa), 2) as gpa
            FROM students s
            JOIN performance_summary ps ON s.student_id = ps.student_id
            GROUP BY s.student_id, s.name, s.grade_level, s.performance_category
            ORDER BY gpa DESC, average_score DESC
            LIMIT ?
        '''
        cursor.execute(query, (limit,))
        performers = [dict(row) for row in cursor.fetchall()]
        
        conn.close()
        
        return jsonify(performers)
    except Exception as e:
        logger.error(f"Error getting top performers: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/top-performers/subject/<subject_name>', methods=['GET'])
def get_top_performers_by_subject(subject_name):
    """Get top performers in a specific subject"""
    try:
        limit = request.args.get('limit', 10, type=int)
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT s.student_id, s.name, s.grade_level,
                   ROUND(AVG(sc.score), 2) as average_score,
                   COUNT(sc.score) as assessments
            FROM students s
            JOIN scores sc ON s.student_id = sc.student_id
            JOIN subjects subj ON sc.subject_id = subj.subject_id
            WHERE subj.subject_name = ?
            GROUP BY s.student_id, s.name, s.grade_level
            ORDER BY average_score DESC
            LIMIT ?
        '''
        cursor.execute(query, (subject_name, limit))
        performers = [dict(row) for row in cursor.fetchall()]
        
        conn.close()
        
        return jsonify(performers)
    except Exception as e:
        logger.error(f"Error getting subject top performers: {e}")
        return jsonify({'error': str(e)}), 500


# ========== TREND ANALYSIS ENDPOINTS ==========

@app.route('/api/trends/attendance', methods=['GET'])
def get_attendance_trends():
    """Get attendance trends"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT month,
                   ROUND(AVG(attendance_rate), 2) as avg_attendance,
                   ROUND(MIN(attendance_rate), 2) as min_attendance,
                   ROUND(MAX(attendance_rate), 2) as max_attendance,
                   COUNT(DISTINCT student_id) as total_students
            FROM attendance
            GROUP BY month
            ORDER BY month
        '''
        cursor.execute(query)
        trends = [dict(row) for row in cursor.fetchall()]
        
        conn.close()
        
        return jsonify(trends)
    except Exception as e:
        logger.error(f"Error getting attendance trends: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/trends/scores', methods=['GET'])
def get_score_trends():
    """Get score trends"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT month,
                   ROUND(AVG(average_score), 2) as average_score,
                   COUNT(DISTINCT student_id) as students_assessed
            FROM performance_summary
            GROUP BY month
            ORDER BY month
        '''
        cursor.execute(query)
        trends = [dict(row) for row in cursor.fetchall()]
        
        conn.close()
        
        return jsonify(trends)
    except Exception as e:
        logger.error(f"Error getting score trends: {e}")
        return jsonify({'error': str(e)}), 500


# ========== SUBJECT ENDPOINTS ==========

@app.route('/api/subjects', methods=['GET'])
def get_subjects():
    """Get all subjects with statistics"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT subj.subject_id, subj.subject_name,
                   COUNT(sc.score) as total_assessments,
                   ROUND(AVG(sc.score), 2) as average_score,
                   ROUND(MIN(sc.score), 2) as min_score,
                   ROUND(MAX(sc.score), 2) as max_score
            FROM subjects subj
            LEFT JOIN scores sc ON subj.subject_id = sc.subject_id
            GROUP BY subj.subject_id, subj.subject_name
        '''
        cursor.execute(query)
        subjects = [dict(row) for row in cursor.fetchall()]
        
        conn.close()
        
        return jsonify(subjects)
    except Exception as e:
        logger.error(f"Error getting subjects: {e}")
        return jsonify({'error': str(e)}), 500


# ========== GRADE LEVEL ENDPOINTS ==========

@app.route('/api/grade-levels', methods=['GET'])
def get_grade_level_stats():
    """Get statistics by grade level"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT s.grade_level,
                   COUNT(DISTINCT s.student_id) as total_students,
                   ROUND(AVG(ps.average_score), 2) as avg_score,
                   ROUND(AVG(ps.gpa), 2) as avg_gpa,
                   ROUND(AVG(a.attendance_rate), 2) as avg_attendance
            FROM students s
            LEFT JOIN performance_summary ps ON s.student_id = ps.student_id
            LEFT JOIN attendance a ON s.student_id = a.student_id
            GROUP BY s.grade_level
            ORDER BY s.grade_level
        '''
        cursor.execute(query)
        grades = [dict(row) for row in cursor.fetchall()]
        
        conn.close()
        
        return jsonify(grades)
    except Exception as e:
        logger.error(f"Error getting grade level stats: {e}")
        return jsonify({'error': str(e)}), 500


# ========== AT-RISK STUDENTS ENDPOINTS ==========

@app.route('/api/at-risk-students', methods=['GET'])
def get_at_risk_students():
    """Get students at risk"""
    try:
        score_threshold = request.args.get('score_threshold', 45, type=float)
        attendance_threshold = request.args.get('attendance_threshold', 70, type=float)
        limit = request.args.get('limit', 20, type=int)
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT s.student_id, s.name, s.grade_level,
                   ROUND(AVG(ps.average_score), 2) as average_score,
                   ROUND(AVG(a.attendance_rate), 2) as avg_attendance,
                   COUNT(DISTINCT ps.month) as months_tracked
            FROM students s
            JOIN performance_summary ps ON s.student_id = ps.student_id
            LEFT JOIN attendance a ON s.student_id = a.student_id
            GROUP BY s.student_id, s.name, s.grade_level
            HAVING (ROUND(AVG(ps.average_score), 2) < ? 
                    OR ROUND(AVG(a.attendance_rate), 2) < ?)
            ORDER BY average_score ASC, avg_attendance ASC
            LIMIT ?
        '''
        cursor.execute(query, (score_threshold, attendance_threshold, limit))
        at_risk = [dict(row) for row in cursor.fetchall()]
        
        conn.close()
        
        return jsonify(at_risk)
    except Exception as e:
        logger.error(f"Error getting at-risk students: {e}")
        return jsonify({'error': str(e)}), 500


# ========== SEARCH & FILTER ENDPOINTS ==========

@app.route('/api/search/students', methods=['GET'])
def search_students():
    """Search students by name"""
    try:
        query_term = request.args.get('q', '', type=str)
        
        if not query_term or len(query_term) < 2:
            return jsonify({'error': 'Query must be at least 2 characters'}), 400
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT student_id, name, grade_level, performance_category
            FROM students
            WHERE name LIKE ? OR CAST(student_id AS TEXT) LIKE ?
            LIMIT 20
        '''
        search_pattern = f'%{query_term}%'
        cursor.execute(query, (search_pattern, search_pattern))
        results = [dict(row) for row in cursor.fetchall()]
        
        conn.close()
        
        return jsonify(results)
    except Exception as e:
        logger.error(f"Error searching students: {e}")
        return jsonify({'error': str(e)}), 500


# ========== EXPORT ENDPOINTS ==========

@app.route('/api/export/students', methods=['GET'])
def export_students():
    """Export student data as CSV"""
    try:
        conn = get_db_connection()
        df = pd.read_sql_query('''
            SELECT s.*, 
                   ROUND(AVG(ps.average_score), 2) as avg_score,
                   ROUND(AVG(ps.gpa), 2) as avg_gpa
            FROM students s
            LEFT JOIN performance_summary ps ON s.student_id = ps.student_id
            GROUP BY s.student_id
        ''', conn)
        conn.close()
        
        output_file = r'D:\Project\reports\students_export.csv'
        df.to_csv(output_file, index=False)
        
        return send_file(output_file, as_attachment=True, download_name='students.csv')
    except Exception as e:
        logger.error(f"Error exporting students: {e}")
        return jsonify({'error': str(e)}), 500


# ========== ERROR HANDLERS ==========

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({'error': 'Endpoint not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    logger.info("Starting Flask API server...")
    app.run(debug=True, host='0.0.0.0', port=5000)
