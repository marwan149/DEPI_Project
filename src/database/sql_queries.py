"""
SQL Queries Module
Contains all SQL queries for data analysis and insights
"""

import sqlite3
import pandas as pd
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class SQLQueries:
    """Manages SQL queries for student performance analysis"""
    
    def __init__(self, db_path):
        """Initialize with database path"""
        self.db_path = db_path
        self.conn = None
    
    def connect(self):
        """Connect to database"""
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        logger.info(f"Connected to database: {self.db_path}")
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
    
    def execute_query(self, query, params=None):
        """Execute a query and return results"""
        try:
            cursor = self.conn.cursor()
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            return cursor.fetchall()
        except Exception as e:
            logger.error(f"Query execution error: {e}")
            return []
    
    def execute_query_df(self, query, params=None):
        """Execute a query and return results as DataFrame"""
        try:
            if params:
                return pd.read_sql_query(query, self.conn, params=params)
            else:
                return pd.read_sql_query(query, self.conn)
        except Exception as e:
            logger.error(f"Query execution error: {e}")
            return pd.DataFrame()
    
    # ========== TOP PERFORMERS QUERIES ==========
    
    def get_top_performers_by_subject(self, subject_name, limit=10):
        """Get top performing students in a specific subject"""
        query = '''
            SELECT 
                s.student_id,
                s.name,
                s.grade_level,
                subj.subject_name,
                ROUND(AVG(sc.score), 2) as average_score,
                COUNT(sc.score) as assessment_count
            FROM students s
            JOIN scores sc ON s.student_id = sc.student_id
            JOIN subjects subj ON sc.subject_id = subj.subject_id
            WHERE subj.subject_name = ?
            GROUP BY s.student_id, s.name, s.grade_level, subj.subject_name
            ORDER BY average_score DESC
            LIMIT ?
        '''
        return self.execute_query_df(query, (subject_name, limit))
    
    def get_top_performers_overall(self, limit=10):
        """Get top performing students overall"""
        query = '''
            SELECT 
                s.student_id,
                s.name,
                s.grade_level,
                s.performance_category,
                s.gpa_category,
                ROUND(AVG(ps.average_score), 2) as avg_score,
                ROUND(AVG(ps.gpa), 2) as avg_gpa
            FROM students s
            JOIN performance_summary ps ON s.student_id = ps.student_id
            GROUP BY s.student_id, s.name, s.grade_level, s.performance_category, s.gpa_category
            ORDER BY avg_gpa DESC, avg_score DESC
            LIMIT ?
        '''
        return self.execute_query_df(query, (limit,))
    
    def get_students_by_performance_level(self, level):
        """Get all students in a specific performance level (High, Medium, Low)"""
        query = '''
            SELECT 
                s.student_id,
                s.name,
                s.grade_level,
                s.performance_category,
                ROUND(AVG(ps.average_score), 2) as average_score,
                COUNT(DISTINCT ps.month) as months_tracked
            FROM students s
            JOIN performance_summary ps ON s.student_id = ps.student_id
            WHERE s.performance_category = ?
            GROUP BY s.student_id, s.name, s.grade_level, s.performance_category
            ORDER BY average_score DESC
        '''
        return self.execute_query_df(query, (level,))
    
    # ========== ATTENDANCE ANALYSIS QUERIES ==========
    
    def get_attendance_trends(self, limit=None):
        """Get attendance trends over time"""
        query = '''
            SELECT 
                a.month,
                ROUND(AVG(a.attendance_rate), 2) as avg_attendance,
                ROUND(MIN(a.attendance_rate), 2) as min_attendance,
                ROUND(MAX(a.attendance_rate), 2) as max_attendance,
                COUNT(DISTINCT a.student_id) as total_students
            FROM attendance a
            GROUP BY a.month
            ORDER BY a.month
        '''
        df = self.execute_query_df(query)
        if limit:
            df = df.tail(limit)
        return df
    
    def get_low_attendance_students(self, threshold=75, limit=10):
        """Get students with low attendance rates"""
        query = '''
            SELECT 
                s.student_id,
                s.name,
                s.grade_level,
                ROUND(AVG(a.attendance_rate), 2) as avg_attendance,
                COUNT(a.attendance_id) as attendance_records
            FROM students s
            JOIN attendance a ON s.student_id = a.student_id
            GROUP BY s.student_id, s.name, s.grade_level
            HAVING ROUND(AVG(a.attendance_rate), 2) < ?
            ORDER BY avg_attendance ASC
            LIMIT ?
        '''
        return self.execute_query_df(query, (threshold, limit))
    
    def get_attendance_by_student(self, student_id):
        """Get detailed attendance records for a student"""
        query = '''
            SELECT 
                a.month,
                ROUND(a.attendance_rate, 2) as attendance_rate,
                ROUND(a.class_participation, 2) as participation,
                ROUND(a.assignment_completion_rate, 2) as assignment_completion
            FROM attendance a
            WHERE a.student_id = ?
            ORDER BY a.month DESC
        '''
        return self.execute_query_df(query, (student_id,))
    
    # ========== MONTHLY SCORE ANALYSIS QUERIES ==========
    
    def get_average_scores_by_month(self, subject_name=None):
        """Get average scores by month (optionally for specific subject)"""
        if subject_name:
            query = '''
                SELECT 
                    sc.month,
                    subj.subject_name,
                    ROUND(AVG(sc.score), 2) as average_score,
                    ROUND(MIN(sc.score), 2) as min_score,
                    ROUND(MAX(sc.score), 2) as max_score,
                    COUNT(sc.score) as assessment_count
                FROM scores sc
                JOIN subjects subj ON sc.subject_id = subj.subject_id
                WHERE subj.subject_name = ?
                GROUP BY sc.month, subj.subject_name
                ORDER BY sc.month DESC
            '''
            return self.execute_query_df(query, (subject_name,))
        else:
            query = '''
                SELECT 
                    sc.month,
                    ROUND(AVG(sc.score), 2) as average_score,
                    ROUND(MIN(sc.score), 2) as min_score,
                    ROUND(MAX(sc.score), 2) as max_score,
                    COUNT(sc.score) as assessment_count
                FROM scores sc
                GROUP BY sc.month
                ORDER BY sc.month DESC
            '''
            return self.execute_query_df(query)
    
    def get_subject_performance_by_month(self):
        """Get performance across all subjects by month"""
        query = '''
            SELECT 
                sc.month,
                subj.subject_name,
                ROUND(AVG(sc.score), 2) as average_score,
                COUNT(DISTINCT sc.student_id) as students_assessed
            FROM scores sc
            JOIN subjects subj ON sc.subject_id = subj.subject_id
            GROUP BY sc.month, subj.subject_name
            ORDER BY sc.month DESC, average_score DESC
        '''
        return self.execute_query_df(query)
    
    def get_scores_by_student_month(self, student_id):
        """Get all scores for a student by month"""
        query = '''
            SELECT 
                ps.month,
                ROUND(ps.average_score, 2) as average_score,
                ROUND(ps.gpa, 2) as gpa,
                ps.performance_level
            FROM performance_summary ps
            WHERE ps.student_id = ?
            ORDER BY ps.month DESC
        '''
        return self.execute_query_df(query, (student_id,))
    
    # ========== GRADE LEVEL ANALYSIS QUERIES ==========
    
    def get_performance_by_grade_level(self):
        """Get performance statistics by grade level"""
        query = '''
            SELECT 
                s.grade_level,
                COUNT(DISTINCT s.student_id) as total_students,
                ROUND(AVG(ps.average_score), 2) as avg_score,
                ROUND(AVG(ps.gpa), 2) as avg_gpa,
                SUM(CASE WHEN s.performance_category = 'High' THEN 1 ELSE 0 END) as high_performers,
                SUM(CASE WHEN s.performance_category = 'Medium' THEN 1 ELSE 0 END) as medium_performers,
                SUM(CASE WHEN s.performance_category = 'Low' THEN 1 ELSE 0 END) as low_performers
            FROM students s
            JOIN performance_summary ps ON s.student_id = ps.student_id
            GROUP BY s.grade_level
            ORDER BY s.grade_level
        '''
        return self.execute_query_df(query)
    
    # ========== CLASS PARTICIPATION & ENGAGEMENT QUERIES ==========
    
    def get_engagement_metrics(self):
        """Get class participation and engagement metrics"""
        query = '''
            SELECT 
                s.student_id,
                s.name,
                s.grade_level,
                ROUND(AVG(a.class_participation), 2) as avg_participation,
                ROUND(AVG(a.assignment_completion_rate), 2) as avg_assignment_completion,
                ROUND(AVG(a.attendance_rate), 2) as avg_attendance,
                ROUND(AVG(s.study_hours_per_week), 2) as avg_study_hours
            FROM students s
            LEFT JOIN attendance a ON s.student_id = a.student_id
            GROUP BY s.student_id, s.name, s.grade_level
            ORDER BY avg_participation DESC
            LIMIT 20
        '''
        return self.execute_query_df(query)
    
    def get_study_correlation(self):
        """Get correlation between study hours and performance"""
        query = '''
            SELECT 
                ROUND(CAST(s.study_hours_per_week AS FLOAT) / 5) * 5 as study_hours_range,
                COUNT(DISTINCT s.student_id) as num_students,
                ROUND(AVG(ps.average_score), 2) as avg_score,
                ROUND(AVG(ps.gpa), 2) as avg_gpa
            FROM students s
            JOIN performance_summary ps ON s.student_id = ps.student_id
            GROUP BY ROUND(CAST(s.study_hours_per_week AS FLOAT) / 5)
            ORDER BY study_hours_range
        '''
        return self.execute_query_df(query)
    
    # ========== SOCIOECONOMIC STATUS ANALYSIS ==========
    
    def get_performance_by_socioeconomic_status(self):
        """Analyze performance by socioeconomic status"""
        query = '''
            SELECT 
                s.socioeconomic_status,
                COUNT(DISTINCT s.student_id) as total_students,
                ROUND(AVG(ps.average_score), 2) as avg_score,
                ROUND(AVG(ps.gpa), 2) as avg_gpa,
                ROUND(AVG(a.attendance_rate), 2) as avg_attendance
            FROM students s
            JOIN performance_summary ps ON s.student_id = ps.student_id
            LEFT JOIN attendance a ON s.student_id = a.student_id
            GROUP BY s.socioeconomic_status
            ORDER BY avg_gpa DESC
        '''
        return self.execute_query_df(query)
    
    # ========== SUBJECT ANALYSIS ==========
    
    def get_subject_statistics(self):
        """Get statistics for each subject"""
        query = '''
            SELECT 
                subj.subject_name,
                COUNT(sc.score) as total_assessments,
                ROUND(AVG(sc.score), 2) as average_score,
                ROUND(MIN(sc.score), 2) as min_score,
                ROUND(MAX(sc.score), 2) as max_score,
                ROUND(CAST(STDDEV_POP(sc.score) AS FLOAT), 2) as std_dev
            FROM scores sc
            JOIN subjects subj ON sc.subject_id = subj.subject_id
            GROUP BY subj.subject_name
            ORDER BY average_score DESC
        '''
        return self.execute_query_df(query)
    
    def get_subject_difficulty_ranking(self):
        """Rank subjects by average scores (lower score = harder)"""
        query = '''
            SELECT 
                subj.subject_name,
                ROUND(AVG(sc.score), 2) as average_score,
                COUNT(DISTINCT sc.student_id) as students_assessed
            FROM scores sc
            JOIN subjects subj ON sc.subject_id = subj.subject_id
            GROUP BY subj.subject_name
            ORDER BY average_score ASC
        '''
        return self.execute_query_df(query)
    
    # ========== AT-RISK STUDENTS QUERIES ==========
    
    def get_at_risk_students(self, avg_score_threshold=45, attendance_threshold=70):
        """Identify students at risk based on scores and attendance"""
        query = '''
            SELECT 
                s.student_id,
                s.name,
                s.grade_level,
                ROUND(AVG(ps.average_score), 2) as avg_score,
                ROUND(AVG(a.attendance_rate), 2) as avg_attendance,
                s.performance_category,
                COUNT(DISTINCT ps.month) as months_tracked
            FROM students s
            JOIN performance_summary ps ON s.student_id = ps.student_id
            LEFT JOIN attendance a ON s.student_id = a.student_id
            GROUP BY s.student_id, s.name, s.grade_level, s.performance_category
            HAVING (ROUND(AVG(ps.average_score), 2) < ? 
                    OR ROUND(AVG(a.attendance_rate), 2) < ?)
            ORDER BY avg_score ASC, avg_attendance ASC
        '''
        return self.execute_query_df(query, (avg_score_threshold, attendance_threshold))
    
    # ========== IMPROVEMENT TRACKING QUERIES ==========
    
    def get_student_progress(self, student_id):
        """Track a student's progress over time"""
        query = '''
            SELECT 
                ps.month,
                ROUND(ps.average_score, 2) as monthly_average,
                ROUND(ps.gpa, 2) as monthly_gpa,
                ps.performance_level,
                ROUND(a.attendance_rate, 2) as attendance,
                ROUND(a.class_participation, 2) as participation
            FROM performance_summary ps
            LEFT JOIN attendance a ON ps.student_id = a.student_id AND ps.month = a.month
            WHERE ps.student_id = ?
            ORDER BY ps.month
        '''
        return self.execute_query_df(query, (student_id,))
    
    def get_improvement_rates(self):
        """Calculate improvement/decline rates for students"""
        query = '''
            WITH monthly_stats AS (
                SELECT 
                    ps.student_id,
                    s.name,
                    ps.month,
                    ROUND(ps.average_score, 2) as score,
                    ROW_NUMBER() OVER (PARTITION BY ps.student_id ORDER BY ps.month) as rn
                FROM performance_summary ps
                JOIN students s ON ps.student_id = s.student_id
            )
            SELECT 
                student_id,
                name,
                COUNT(*) as months_tracked,
                ROUND((
                    SELECT score FROM monthly_stats m2 
                    WHERE m2.student_id = m1.student_id 
                    ORDER BY m2.rn DESC LIMIT 1
                ) - (
                    SELECT score FROM monthly_stats m3 
                    WHERE m3.student_id = m1.student_id 
                    ORDER BY m3.rn ASC LIMIT 1
                ), 2) as score_improvement
            FROM monthly_stats m1
            GROUP BY student_id, name
            ORDER BY score_improvement DESC
        '''
        return self.execute_query_df(query)
    
    # ========== SUMMARY REPORTS ==========
    
    def get_overall_statistics(self):
        """Get overall system statistics"""
        query = '''
            SELECT 
                COUNT(DISTINCT s.student_id) as total_students,
                (SELECT COUNT(*) FROM subjects) as total_subjects,
                (SELECT COUNT(*) FROM scores) as total_assessments,
                ROUND((SELECT AVG(average_score) FROM performance_summary), 2) as overall_avg_score,
                ROUND((SELECT AVG(gpa) FROM performance_summary), 2) as overall_avg_gpa,
                ROUND((SELECT AVG(attendance_rate) FROM attendance), 2) as overall_avg_attendance
            FROM students s
        '''
        return self.execute_query_df(query)
    
    def get_all_students_summary(self):
        """Get summary for all students"""
        query = '''
            SELECT 
                s.student_id,
                s.name,
                s.grade_level,
                s.socioeconomic_status,
                ROUND(AVG(ps.average_score), 2) as avg_score,
                ROUND(AVG(ps.gpa), 2) as avg_gpa,
                s.performance_category,
                ROUND(AVG(a.attendance_rate), 2) as avg_attendance
            FROM students s
            LEFT JOIN performance_summary ps ON s.student_id = ps.student_id
            LEFT JOIN attendance a ON s.student_id = a.student_id
            GROUP BY s.student_id, s.name, s.grade_level, s.socioeconomic_status, s.performance_category
            ORDER BY avg_gpa DESC
        '''
        return self.execute_query_df(query)


def main():
    """Main execution function - run sample queries"""
    from utils.paths import PathManager
    db_path = str(PathManager.database() / 'student_performance.db')
    queries = SQLQueries(db_path)
    queries.connect()
    
    print("\n" + "="*60)
    print("OVERALL STATISTICS")
    print("="*60)
    stats = queries.get_overall_statistics()
    print(stats.to_string())
    
    print("\n" + "="*60)
    print("TOP 10 OVERALL PERFORMERS")
    print("="*60)
    top_performers = queries.get_top_performers_overall(10)
    print(top_performers.to_string())
    
    print("\n" + "="*60)
    print("SUBJECT STATISTICS")
    print("="*60)
    subject_stats = queries.get_subject_statistics()
    print(subject_stats.to_string())
    
    print("\n" + "="*60)
    print("PERFORMANCE BY GRADE LEVEL")
    print("="*60)
    grade_perf = queries.get_performance_by_grade_level()
    print(grade_perf.to_string())
    
    print("\n" + "="*60)
    print("LOW ATTENDANCE STUDENTS")
    print("="*60)
    low_att = queries.get_low_attendance_students(75, 10)
    print(low_att.to_string())
    
    print("\n" + "="*60)
    print("AT-RISK STUDENTS")
    print("="*60)
    at_risk = queries.get_at_risk_students(45, 70)
    print(at_risk.to_string())
    
    queries.close()


if __name__ == "__main__":
    main()
