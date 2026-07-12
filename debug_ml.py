import sys
from pathlib import Path
proj = Path('C:/Project')
sys.path.insert(0, str(proj / 'src'))
from config import settings
import pandas as pd
from analytics.advanced_analytics import AdvancedAnalytics
from data_processing.preprocessor import DataPreprocessor

print('PROCESSED_PATH', settings.PROCESSED_DATA_FILE)
print('RAW_PATH', settings.RAW_DATA_FILE)
print('processed exists', settings.PROCESSED_DATA_FILE.exists(), 'raw exists', settings.RAW_DATA_FILE.exists())
if settings.PROCESSED_DATA_FILE.exists():
    df = pd.read_csv(settings.PROCESSED_DATA_FILE)
else:
    df = DataPreprocessor(str(settings.RAW_DATA_FILE)).preprocess()
print('shape', df.shape)
print('columns', df.columns.tolist())
keys = ['Math_score','Physics_score','Chemistry_score','Biology_score','English_score','CS_score','attendance','study_hours_per_week','class_participation','assignment_completion_rate','library_visits_per_month','extracurricular_activities']
print({k: k in df.columns for k in keys})
try:
    analytics = AdvancedAnalytics(df)
    ca = analytics.identify_learning_patterns()
    print('cluster keys', list(ca.keys())[:5])
    ps = analytics.predict_student_success()
    print('prediction_summary', ps)
except Exception as e:
    import traceback
    traceback.print_exc()
