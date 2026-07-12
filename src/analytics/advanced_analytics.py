"""
Advanced Data Analysis Service
Machine learning and statistical analysis for student performance
"""

import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.ensemble import RandomForestClassifier
from datetime import datetime, timedelta
import logging
from typing import Dict, List, Tuple

logger = logging.getLogger(__name__)

class AdvancedAnalytics:
    """Advanced analytics and ML operations"""
    
    def __init__(self, df: pd.DataFrame):
        """Initialize with dataframe"""
        self.df = df
        self.scaler = StandardScaler()
    
    def identify_learning_patterns(self) -> Dict:
        """
        Identify learning patterns using clustering
        """
        try:
            # Prepare features
            features = ['Math_score', 'Physics_score', 'Chemistry_score',
                       'Biology_score', 'English_score', 'CS_score',
                       'attendance', 'study_hours_per_week']
            
            df_features = self.df[features].fillna(self.df[features].mean())
            
            # Standardize features
            df_scaled = self.scaler.fit_transform(df_features)
            
            # Apply K-means clustering
            kmeans = KMeans(n_clusters=4, random_state=42)
            clusters = kmeans.fit_predict(df_scaled)
            
            self.df['learning_pattern'] = clusters
            
            # Characterize clusters
            cluster_analysis = {}
            for cluster in range(4):
                cluster_data = self.df[self.df['learning_pattern'] == cluster]
                cluster_analysis[f"Cluster_{cluster}"] = {
                    "size": int(len(cluster_data)),
                    "avg_score": float(cluster_data[features[:-2]].mean().mean()),
                    "avg_attendance": float(cluster_data['attendance'].mean()),
                    "avg_study_hours": float(cluster_data['study_hours_per_week'].mean())
                }
            
            logger.info("✓ Learning patterns identified")
            return cluster_analysis
        except Exception as e:
            logger.error(f"Error identifying learning patterns: {e}")
            return {}
    
    def predict_student_success(self) -> Dict:
        """
        Predict student success likelihood using ML
        """
        try:
            # Prepare training data
            features = ['attendance', 'study_hours_per_week', 'class_participation',
                       'assignment_completion_rate', 'library_visits_per_month',
                       'extracurricular_activities']
            
            X = self.df[features].fillna(self.df[features].mean())
            
            # Create target: students with average score > 70
            avg_scores = self.df[['Math_score', 'Physics_score', 'Chemistry_score',
                                 'Biology_score', 'English_score', 'CS_score']].mean(axis=1)
            y = (avg_scores > 70).astype(int)
            
            # Train random forest
            rf_model = RandomForestClassifier(n_estimators=100, random_state=42)
            rf_model.fit(X, y)
            
            # Get feature importance
            feature_importance = {feature: float(value) for feature, value in zip(features, rf_model.feature_importances_)}
            
            # Make predictions
            predictions = rf_model.predict_proba(X)
            
            logger.info("✓ Student success predictions generated")
            
            return {
                "model_accuracy": float(rf_model.score(X, y)),
                "feature_importance": feature_importance,
                "success_rates": {
                    "high_success": int(np.sum(predictions[:, 1] > 0.7)),
                    "medium_success": int(np.sum((predictions[:, 1] > 0.4) & (predictions[:, 1] <= 0.7))),
                    "low_success": int(np.sum(predictions[:, 1] <= 0.4))
                }
            }
        except Exception as e:
            logger.error(f"Error predicting student success: {e}")
            return {}
    
    def correlation_analysis(self) -> Dict:
        """
        Analyze correlations between variables
        """
        try:
            # Select numeric columns
            numeric_df = self.df.select_dtypes(include=[np.number])
            
            # Compute correlation matrix
            corr_matrix = numeric_df.corr()
            
            # Extract top correlations with academic performance
            avg_scores = self.df[['Math_score', 'Physics_score', 'Chemistry_score',
                                 'Biology_score', 'English_score', 'CS_score']].mean(axis=1)
            
            correlations_with_performance = {}
            for col in numeric_df.columns:
                if col not in ['Math_score', 'Physics_score', 'Chemistry_score',
                             'Biology_score', 'English_score', 'CS_score']:
                    corr = avg_scores.corr(numeric_df[col])
                    correlations_with_performance[col] = float(corr) if not np.isnan(corr) else 0
            
            logger.info("✓ Correlation analysis completed")
            
            return correlations_with_performance
        except Exception as e:
            logger.error(f"Error in correlation analysis: {e}")
            return {}
    
    def performance_forecast(self, months_ahead: int = 3) -> Dict:
        """
        Forecast future performance trends
        """
        try:
            # Group by month and calculate averages
            if 'date' not in self.df.columns:
                return {"error": "Date column required for forecasting"}
            
            self.df['date'] = pd.to_datetime(self.df['date'])
            monthly_data = self.df.groupby(self.df['date'].dt.to_period('M')).agg({
                'Math_score': 'mean',
                'Physics_score': 'mean',
                'attendance': 'mean'
            })
            
            # Simple exponential smoothing forecast
            forecast_data = {}
            for col in monthly_data.columns:
                values = monthly_data[col].values
                # Simple trend
                trend = np.polyfit(range(len(values)), values, 1)[0]
                last_value = values[-1]
                
                forecast = []
                for i in range(1, months_ahead + 1):
                    forecast.append(float(last_value + (trend * i)))
                
                forecast_data[col] = forecast
            
            logger.info("✓ Performance forecast generated")
            
            return {
                "forecast_months": months_ahead,
                "predictions": forecast_data
            }
        except Exception as e:
            logger.error(f"Error in performance forecast: {e}")
            return {}
    
    def risk_assessment(self) -> Dict:
        """
        Comprehensive risk assessment for each student
        """
        try:
            risk_factors = []
            
            for idx, row in self.df.iterrows():
                avg_score = row[['Math_score', 'Physics_score', 'Chemistry_score',
                               'Biology_score', 'English_score', 'CS_score']].mean()
                
                risk_level = 0
                risk_reasons = []
                
                if avg_score < 40:
                    risk_level += 3
                    risk_reasons.append("Very low academic performance")
                elif avg_score < 50:
                    risk_level += 2
                    risk_reasons.append("Low academic performance")
                
                if row.get('attendance', 100) < 70:
                    risk_level += 2
                    risk_reasons.append("Poor attendance")
                
                if row.get('study_hours_per_week', 0) < 10:
                    risk_level += 1
                    risk_reasons.append("Low study hours")
                
                if row.get('class_participation', 50) < 40:
                    risk_level += 1
                    risk_reasons.append("Low class participation")
                
                risk_category = "Low"
                if risk_level >= 5:
                    risk_category = "Critical"
                elif risk_level >= 3:
                    risk_category = "High"
                elif risk_level >= 1:
                    risk_category = "Medium"
                
                risk_factors.append({
                    "student_id": row.get('student_id', idx),
                    "risk_level": risk_level,
                    "risk_category": risk_category,
                    "reasons": risk_reasons
                })
            
            logger.info("✓ Risk assessment completed")
            
            return {
                "total_students": len(risk_factors),
                "critical_risk": sum(1 for r in risk_factors if r['risk_category'] == 'Critical'),
                "high_risk": sum(1 for r in risk_factors if r['risk_category'] == 'High'),
                "medium_risk": sum(1 for r in risk_factors if r['risk_category'] == 'Medium'),
                "details": risk_factors
            }
        except Exception as e:
            logger.error(f"Error in risk assessment: {e}")
            return {}
