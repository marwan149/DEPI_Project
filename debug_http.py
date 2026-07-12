import sys
from pathlib import Path
proj = Path('C:/Project')
sys.path.insert(0, str(proj / 'src'))
from config import settings
import pandas as pd
from analytics.advanced_analytics import AdvancedAnalytics
from data_processing.preprocessor import DataPreprocessor
import urllib.request, json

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
req = urllib.request.Request('http://localhost:8000/api/v1/auth/login', method='POST', data=json.dumps({'username':'demo','password':'demo'}).encode('utf-8'), headers={'Content-Type':'application/json'})
with urllib.request.urlopen(req) as resp:
    token = json.loads(resp.read().decode('utf-8'))['access_token']
print('TOKEN_OK')
req2 = urllib.request.Request('http://localhost:8000/api/v1/analytics/ml-clustering', headers={'Authorization': f'Bearer {token}'})
try:
    with urllib.request.urlopen(req2) as resp:
        print('STATUS', resp.status)
        print(resp.read().decode('utf-8'))
except urllib.error.HTTPError as e:
    print('ERROR', e.code)
    body = e.read().decode('utf-8')
    print('BODY', body)
