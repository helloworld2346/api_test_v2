import warnings
import os
from src.processor import run_step_1_prepare, run_step_2_api, run_step_3_compare
from src.config import ACTUAL_SPLIT_PATH

warnings.filterwarnings("ignore")

if __name__ == "__main__":
    for folder in ['inputs', 'outputs']:
        if not os.path.exists(folder): os.makedirs(folder)
    
    print("🚀 API Test Tool Started")
    
    run_step_1_prepare()
    run_step_2_api()
    
    if os.path.exists(ACTUAL_SPLIT_PATH):
        run_step_3_compare()
        print("🏁 All phases completed!")
    else:
        print("ℹ️ Skip Step 3: Actual split file not found.")