"""
Visualization Module
Creates charts and visualizations using Matplotlib and Seaborn
"""

import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
from src.database.sql_queries import SQLQueries
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (14, 8)
plt.rcParams['font.size'] = 10


class PerformanceVisualizations:
    """Generates visualizations for student performance data"""
    
    def __init__(self, db_path, output_dir):
        """Initialize visualizations module"""
        self.db_path = db_path
        self.output_dir = output_dir
        self.queries = SQLQueries(db_path)
        self.queries.connect()
    
    def close(self):
        """Close database connection"""
        self.queries.close()
    
    def save_figure(self, fig, filename):
        """Save figure to file"""
        filepath = f"{self.output_dir}/{filename}"
        fig.tight_layout()
        fig.savefig(filepath, dpi=300, bbox_inches='tight')
        logger.info(f"Figure saved: {filepath}")
        plt.close(fig)
        return filepath
    
    # ========== SCORE TREND VISUALIZATIONS ==========
    
    def plot_score_trends_by_month(self):
        """Plot average score trends over months"""
        df = self.queries.get_average_scores_by_month()
        
        fig, ax = plt.subplots(figsize=(14, 6))
        df_sorted = df.sort_values('month')
        ax.plot(df_sorted['month'], df_sorted['average_score'], marker='o', 
                linewidth=2, markersize=8, color='#2E86AB')
        ax.fill_between(range(len(df_sorted)), df_sorted['average_score'], 
                        alpha=0.3, color='#2E86AB')
        
        ax.set_title('Average Score Trends Over Time', fontsize=16, fontweight='bold')
        ax.set_xlabel('Month', fontsize=12)
        ax.set_ylabel('Average Score', fontsize=12)
        ax.grid(True, alpha=0.3)
        plt.xticks(rotation=45)
        
        return self.save_figure(fig, 'score_trends.png')
    
    def plot_subject_performance_over_time(self):
        """Plot performance trends for each subject"""
        df = self.queries.get_subject_performance_by_month()
        
        fig, ax = plt.subplots(figsize=(14, 8))
        
        for subject in df['subject_name'].unique():
            subject_data = df[df['subject_name'] == subject].sort_values('month')
            ax.plot(subject_data['month'], subject_data['average_score'], 
                   marker='o', label=subject, linewidth=2, markersize=6)
        
        ax.set_title('Subject Performance Trends Over Time', fontsize=16, fontweight='bold')
        ax.set_xlabel('Month', fontsize=12)
        ax.set_ylabel('Average Score', fontsize=12)
        ax.legend(loc='best', fontsize=10)
        ax.grid(True, alpha=0.3)
        plt.xticks(rotation=45)
        
        return self.save_figure(fig, 'subject_performance_trends.png')
    
    # ========== ATTENDANCE VISUALIZATIONS ==========
    
    def plot_attendance_trends(self):
        """Plot attendance trends over time"""
        df = self.queries.get_attendance_trends()
        
        fig, ax = plt.subplots(figsize=(14, 6))
        df_sorted = df.sort_values('month')
        
        ax.fill_between(range(len(df_sorted)), df_sorted['min_attendance'], 
                        df_sorted['max_attendance'], alpha=0.2, color='#A23B72', label='Min-Max Range')
        ax.plot(df_sorted['month'], df_sorted['avg_attendance'], marker='o', 
                linewidth=2, markersize=8, color='#F18F01', label='Average Attendance')
        
        ax.set_title('Attendance Rate Trends', fontsize=16, fontweight='bold')
        ax.set_xlabel('Month', fontsize=12)
        ax.set_ylabel('Attendance Rate (%)', fontsize=12)
        ax.legend(loc='best', fontsize=10)
        ax.grid(True, alpha=0.3)
        ax.set_ylim([0, 105])
        plt.xticks(rotation=45)
        
        return self.save_figure(fig, 'attendance_trends.png')
    
    def plot_attendance_distribution(self):
        """Plot distribution of attendance rates"""
        # Get all attendance data
        query = '''
            SELECT attendance_rate FROM attendance
        '''
        df = pd.read_sql_query(query, self.queries.conn)
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
        
        # Histogram
        ax1.hist(df['attendance_rate'], bins=30, color='#2E86AB', alpha=0.7, edgecolor='black')
        ax1.axvline(df['attendance_rate'].mean(), color='red', linestyle='--', linewidth=2, label=f"Mean: {df['attendance_rate'].mean():.2f}%")
        ax1.set_title('Attendance Rate Distribution', fontsize=14, fontweight='bold')
        ax1.set_xlabel('Attendance Rate (%)', fontsize=11)
        ax1.set_ylabel('Frequency', fontsize=11)
        ax1.legend()
        ax1.grid(True, alpha=0.3, axis='y')
        
        # Box plot
        box_data = [df['attendance_rate']]
        bp = ax2.boxplot(box_data, labels=['Attendance Rate'], patch_artist=True)
        for patch in bp['boxes']:
            patch.set_facecolor('#2E86AB')
        ax2.set_title('Attendance Rate Box Plot', fontsize=14, fontweight='bold')
        ax2.set_ylabel('Attendance Rate (%)', fontsize=11)
        ax2.grid(True, alpha=0.3, axis='y')
        
        return self.save_figure(fig, 'attendance_distribution.png')
    
    # ========== PERFORMANCE CATEGORY VISUALIZATIONS ==========
    
    def plot_performance_distribution(self):
        """Plot distribution of performance categories"""
        query = '''
            SELECT performance_category, COUNT(*) as count
            FROM students
            GROUP BY performance_category
        '''
        df = pd.read_sql_query(query, self.queries.conn)
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
        
        colors = {'High': '#06A77D', 'Medium': '#FFB703', 'Low': '#FB5607'}
        color_list = [colors.get(cat, '#999999') for cat in df['performance_category']]
        
        # Pie chart
        ax1.pie(df['count'], labels=df['performance_category'], autopct='%1.1f%%', 
               colors=color_list, startangle=90, textprops={'fontsize': 11})
        ax1.set_title('Performance Distribution', fontsize=14, fontweight='bold')
        
        # Bar chart
        ax2.bar(df['performance_category'], df['count'], color=color_list, edgecolor='black', alpha=0.8)
        ax2.set_title('Performance Category Counts', fontsize=14, fontweight='bold')
        ax2.set_ylabel('Number of Students', fontsize=11)
        ax2.grid(True, alpha=0.3, axis='y')
        
        for i, v in enumerate(df['count']):
            ax2.text(i, v + 5, str(v), ha='center', va='bottom', fontweight='bold')
        
        return self.save_figure(fig, 'performance_distribution.png')
    
    def plot_gpa_distribution(self):
        """Plot GPA distribution"""
        query = '''
            SELECT gpa_category, COUNT(*) as count
            FROM students
            GROUP BY gpa_category
        '''
        df = pd.read_sql_query(query, self.queries.conn)
        
        fig, ax = plt.subplots(figsize=(10, 6))
        
        colors = {'Excellent': '#06A77D', 'Good': '#FFB703', 'Average': '#FB5607', 'Below Average': '#D62828'}
        color_list = [colors.get(cat, '#999999') for cat in df['gpa_category']]
        
        bars = ax.barh(df['gpa_category'], df['count'], color=color_list, edgecolor='black', alpha=0.8)
        ax.set_title('GPA Category Distribution', fontsize=14, fontweight='bold')
        ax.set_xlabel('Number of Students', fontsize=11)
        
        for i, v in enumerate(df['count']):
            ax.text(v + 5, i, str(v), va='center', fontweight='bold')
        
        ax.grid(True, alpha=0.3, axis='x')
        
        return self.save_figure(fig, 'gpa_distribution.png')
    
    # ========== GRADE LEVEL VISUALIZATIONS ==========
    
    def plot_performance_by_grade_level(self):
        """Plot performance metrics by grade level"""
        df = self.queries.get_performance_by_grade_level()
        
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(14, 10))
        
        # Average Score by Grade
        ax1.bar(df['grade_level'], df['avg_score'], color='#2E86AB', alpha=0.8, edgecolor='black')
        ax1.set_title('Average Score by Grade Level', fontsize=12, fontweight='bold')
        ax1.set_ylabel('Average Score', fontsize=10)
        ax1.grid(True, alpha=0.3, axis='y')
        
        # Average GPA by Grade
        ax2.bar(df['grade_level'], df['avg_gpa'], color='#F18F01', alpha=0.8, edgecolor='black')
        ax2.set_title('Average GPA by Grade Level', fontsize=12, fontweight='bold')
        ax2.set_ylabel('Average GPA', fontsize=10)
        ax2.grid(True, alpha=0.3, axis='y')
        
        # Student Count by Grade
        ax3.bar(df['grade_level'], df['total_students'], color='#06A77D', alpha=0.8, edgecolor='black')
        ax3.set_title('Student Count by Grade Level', fontsize=12, fontweight='bold')
        ax3.set_ylabel('Number of Students', fontsize=10)
        ax3.set_xlabel('Grade Level', fontsize=10)
        ax3.grid(True, alpha=0.3, axis='y')
        
        # Performance Categories by Grade
        x = range(len(df))
        width = 0.25
        ax4.bar([i - width for i in x], df['high_performers'], width, label='High', color='#06A77D', alpha=0.8)
        ax4.bar([i for i in x], df['medium_performers'], width, label='Medium', color='#FFB703', alpha=0.8)
        ax4.bar([i + width for i in x], df['low_performers'], width, label='Low', color='#FB5607', alpha=0.8)
        ax4.set_title('Performance Categories by Grade', fontsize=12, fontweight='bold')
        ax4.set_ylabel('Number of Students', fontsize=10)
        ax4.set_xlabel('Grade Level', fontsize=10)
        ax4.set_xticks(x)
        ax4.set_xticklabels(df['grade_level'])
        ax4.legend()
        ax4.grid(True, alpha=0.3, axis='y')
        
        return self.save_figure(fig, 'performance_by_grade_level.png')
    
    # ========== SUBJECT ANALYSIS VISUALIZATIONS ==========
    
    def plot_subject_statistics(self):
        """Plot statistics for each subject"""
        df = self.queries.get_subject_statistics()
        
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(14, 10))
        
        # Average Score by Subject
        colors_subjects = plt.cm.Set3(range(len(df)))
        ax1.bar(df['subject_name'], df['average_score'], color=colors_subjects, alpha=0.8, edgecolor='black')
        ax1.set_title('Average Score by Subject', fontsize=12, fontweight='bold')
        ax1.set_ylabel('Average Score', fontsize=10)
        ax1.grid(True, alpha=0.3, axis='y')
        plt.setp(ax1.xaxis.get_majorticklabels(), rotation=45, ha='right')
        
        # Score Range by Subject (min-max)
        ax2.vlines(df['subject_name'], df['min_score'], df['max_score'], colors=colors_subjects, linewidth=4, alpha=0.7)
        ax2.scatter(df['subject_name'], df['average_score'], color='red', s=100, zorder=5, marker='D', label='Average')
        ax2.set_title('Score Range by Subject', fontsize=12, fontweight='bold')
        ax2.set_ylabel('Score', fontsize=10)
        ax2.legend()
        ax2.grid(True, alpha=0.3, axis='y')
        plt.setp(ax2.xaxis.get_majorticklabels(), rotation=45, ha='right')
        
        # Assessment Count by Subject
        ax3.bar(df['subject_name'], df['total_assessments'], color=colors_subjects, alpha=0.8, edgecolor='black')
        ax3.set_title('Total Assessments by Subject', fontsize=12, fontweight='bold')
        ax3.set_ylabel('Number of Assessments', fontsize=10)
        ax3.grid(True, alpha=0.3, axis='y')
        plt.setp(ax3.xaxis.get_majorticklabels(), rotation=45, ha='right')
        
        # Standard Deviation by Subject (Score Variability)
        ax4.bar(df['subject_name'], df['std_dev'], color=colors_subjects, alpha=0.8, edgecolor='black')
        ax4.set_title('Score Variability by Subject', fontsize=12, fontweight='bold')
        ax4.set_ylabel('Standard Deviation', fontsize=10)
        ax4.grid(True, alpha=0.3, axis='y')
        plt.setp(ax4.xaxis.get_majorticklabels(), rotation=45, ha='right')
        
        return self.save_figure(fig, 'subject_statistics.png')
    
    # ========== ENGAGEMENT VISUALIZATIONS ==========
    
    def plot_engagement_metrics(self):
        """Plot engagement metrics"""
        df = self.queries.get_engagement_metrics()
        
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(14, 10))
        
        # Sort by participation
        df_sorted = df.sort_values('avg_participation', ascending=False).head(15)
        
        # Class Participation
        ax1.barh(range(len(df_sorted)), df_sorted['avg_participation'], color='#2E86AB', alpha=0.8)
        ax1.set_yticks(range(len(df_sorted)))
        ax1.set_yticklabels([name[:15] for name in df_sorted['name']], fontsize=8)
        ax1.set_title('Top 15 Students by Class Participation', fontsize=12, fontweight='bold')
        ax1.set_xlabel('Average Participation Score', fontsize=10)
        ax1.grid(True, alpha=0.3, axis='x')
        
        # Assignment Completion
        ax2.scatter(df['avg_attendance'], df['avg_assignment_completion'], 
                   s=100, alpha=0.6, c=df['avg_participation'], cmap='viridis')
        ax2.set_title('Assignment Completion vs Attendance', fontsize=12, fontweight='bold')
        ax2.set_xlabel('Average Attendance (%)', fontsize=10)
        ax2.set_ylabel('Assignment Completion Rate', fontsize=10)
        ax2.grid(True, alpha=0.3)
        cbar = plt.colorbar(ax2.collections[0], ax=ax2)
        cbar.set_label('Participation', fontsize=9)
        
        # Study Hours Distribution
        study_range = df['avg_study_hours'].astype(int)
        ax3.hist(study_range, bins=15, color='#F18F01', alpha=0.7, edgecolor='black')
        ax3.axvline(df['avg_study_hours'].mean(), color='red', linestyle='--', linewidth=2, label=f"Mean: {df['avg_study_hours'].mean():.2f}h")
        ax3.set_title('Study Hours Distribution', fontsize=12, fontweight='bold')
        ax3.set_xlabel('Average Study Hours per Week', fontsize=10)
        ax3.set_ylabel('Frequency', fontsize=10)
        ax3.legend()
        ax3.grid(True, alpha=0.3, axis='y')
        
        # Participation vs GPA correlation
        correlation = df['avg_participation'].corr(df['avg_study_hours'])
        ax4.scatter(df['avg_participation'], df['avg_study_hours'], 
                   s=100, alpha=0.6, color='#06A77D')
        ax4.set_title(f'Participation vs Study Hours\n(Correlation: {correlation:.3f})', fontsize=12, fontweight='bold')
        ax4.set_xlabel('Average Participation Score', fontsize=10)
        ax4.set_ylabel('Average Study Hours per Week', fontsize=10)
        ax4.grid(True, alpha=0.3)
        
        return self.save_figure(fig, 'engagement_metrics.png')
    
    # ========== SOCIOECONOMIC STATUS ANALYSIS ==========
    
    def plot_socioeconomic_analysis(self):
        """Plot analysis by socioeconomic status"""
        df = self.queries.get_performance_by_socioeconomic_status()
        
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(14, 10))
        
        colors_ses = plt.cm.Set2(range(len(df)))
        
        # Average Score by SES
        ax1.bar(df['socioeconomic_status'], df['avg_score'], color=colors_ses, alpha=0.8, edgecolor='black')
        ax1.set_title('Average Score by Socioeconomic Status', fontsize=12, fontweight='bold')
        ax1.set_ylabel('Average Score', fontsize=10)
        ax1.grid(True, alpha=0.3, axis='y')
        plt.setp(ax1.xaxis.get_majorticklabels(), rotation=45, ha='right')
        
        # Average GPA by SES
        ax2.bar(df['socioeconomic_status'], df['avg_gpa'], color=colors_ses, alpha=0.8, edgecolor='black')
        ax2.set_title('Average GPA by Socioeconomic Status', fontsize=12, fontweight='bold')
        ax2.set_ylabel('Average GPA', fontsize=10)
        ax2.grid(True, alpha=0.3, axis='y')
        plt.setp(ax2.xaxis.get_majorticklabels(), rotation=45, ha='right')
        
        # Attendance by SES
        ax3.bar(df['socioeconomic_status'], df['avg_attendance'], color=colors_ses, alpha=0.8, edgecolor='black')
        ax3.set_title('Average Attendance by Socioeconomic Status', fontsize=12, fontweight='bold')
        ax3.set_ylabel('Average Attendance (%)', fontsize=10)
        ax3.grid(True, alpha=0.3, axis='y')
        ax3.set_ylim([0, 105])
        plt.setp(ax3.xaxis.get_majorticklabels(), rotation=45, ha='right')
        
        # Student Count by SES
        ax4.pie(df['total_students'], labels=df['socioeconomic_status'], autopct='%1.1f%%',
               colors=colors_ses, startangle=90, textprops={'fontsize': 10})
        ax4.set_title('Student Distribution by SES', fontsize=12, fontweight='bold')
        
        return self.save_figure(fig, 'socioeconomic_analysis.png')
    
    # ========== AT-RISK STUDENTS VISUALIZATION ==========
    
    def plot_at_risk_students(self):
        """Plot at-risk students analysis"""
        df = self.queries.get_at_risk_students(45, 70)
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
        
        # Scatter plot of at-risk students
        color_map = {'High': '#06A77D', 'Medium': '#FFB703', 'Low': '#FB5607'}
        colors = [color_map.get(cat, '#999999') for cat in df['performance_category']]
        
        scatter = ax1.scatter(df['avg_attendance'], df['avg_score'], 
                             s=150, c=colors, alpha=0.7, edgecolor='black', linewidth=1.5)
        
        # Add reference lines
        ax1.axhline(y=45, color='red', linestyle='--', linewidth=2, alpha=0.5, label='Score Threshold (45)')
        ax1.axvline(x=70, color='orange', linestyle='--', linewidth=2, alpha=0.5, label='Attendance Threshold (70%)')
        
        ax1.set_title('At-Risk Students Analysis', fontsize=14, fontweight='bold')
        ax1.set_xlabel('Average Attendance (%)', fontsize=11)
        ax1.set_ylabel('Average Score', fontsize=11)
        ax1.legend(fontsize=10)
        ax1.grid(True, alpha=0.3)
        
        # Risk distribution
        risk_counts = df['performance_category'].value_counts()
        colors_risk = [color_map.get(cat, '#999999') for cat in risk_counts.index]
        
        ax2.bar(risk_counts.index, risk_counts.values, color=colors_risk, alpha=0.8, edgecolor='black')
        ax2.set_title('At-Risk Students by Performance Level', fontsize=14, fontweight='bold')
        ax2.set_ylabel('Number of Students', fontsize=11)
        ax2.grid(True, alpha=0.3, axis='y')
        
        for i, v in enumerate(risk_counts.values):
            ax2.text(i, v + 2, str(v), ha='center', fontweight='bold')
        
        return self.save_figure(fig, 'at_risk_students.png')
    
    def generate_all_visualizations(self):
        """Generate all visualizations"""
        logger.info("="*60)
        logger.info("Generating all visualizations...")
        logger.info("="*60)
        
        visualizations = [
            ('Score Trends', self.plot_score_trends_by_month),
            ('Subject Performance Over Time', self.plot_subject_performance_over_time),
            ('Attendance Trends', self.plot_attendance_trends),
            ('Attendance Distribution', self.plot_attendance_distribution),
            ('Performance Distribution', self.plot_performance_distribution),
            ('GPA Distribution', self.plot_gpa_distribution),
            ('Performance by Grade Level', self.plot_performance_by_grade_level),
            ('Subject Statistics', self.plot_subject_statistics),
            ('Engagement Metrics', self.plot_engagement_metrics),
            ('Socioeconomic Analysis', self.plot_socioeconomic_analysis),
            ('At-Risk Students', self.plot_at_risk_students),
        ]
        
        results = {}
        for name, func in visualizations:
            try:
                logger.info(f"Generating: {name}...")
                filepath = func()
                results[name] = filepath
                logger.info(f"✓ {name} completed")
            except Exception as e:
                logger.error(f"✗ Error generating {name}: {e}")
        
        logger.info("="*60)
        logger.info("All visualizations generated!")
        logger.info("="*60)
        
        return results


def main():
    """Main execution function"""
    from utils.paths import PathManager
    db_path = str(PathManager.database() / 'student_performance.db')
    output_dir = str(PathManager.visualizations())
    
    import os
    os.makedirs(output_dir, exist_ok=True)
    
    viz = PerformanceVisualizations(db_path, output_dir)
    results = viz.generate_all_visualizations()
    
    print("\nGenerated Visualizations:")
    for name, path in results.items():
        print(f"  ✓ {name}: {path}")
    
    viz.close()


if __name__ == "__main__":
    main()
