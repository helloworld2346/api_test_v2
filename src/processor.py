import pandas as pd
import os
import re
from concurrent.futures import ThreadPoolExecutor
from src.parser import split_address
from src.api_client import call_convert_api
from src.excel_utils import save_to_excel, apply_styles
from src.config import *

def clean_for_compare(text):
    if not text or not isinstance(text, str):
        return ""
    text = text.lower().strip()
    
    hcm_variants = ["thành phố hồ chí minh", "tp. hồ chí minh", "tp.hcm", "tp hcm", "tp hồ chí minh"]
    for variant in hcm_variants:
        text = text.replace(variant, "hồ chí minh")
    
    prefixes = [
        "thành phố ", "tp. ", "tp ", "tỉnh ", "quận ", 
        "q. ", "q ", "huyện ", "h. ", "phường ", "p. ", "p ", "xã "
    ]
    for p in prefixes:
        text = text.replace(p, "")
    text = re.sub(r'\b0+(\d+)', r'\1', text)
    
    return " ".join(text.split())

def run_step_1_prepare():
    print("Step 1: Splitting all addresses (Input & Actual)...")
    
    if os.path.exists(INPUT_PATH):
        df_in = pd.read_excel(INPUT_PATH).dropna(subset=['input_address']).reset_index(drop=True)
        split_in = pd.DataFrame(df_in['input_address'].apply(split_address).tolist())
        save_to_excel(pd.concat([df_in[['input_address']], split_in], axis=1), INPUT_SPLIT_PATH)
        print(f"Created: {INPUT_SPLIT_PATH}")

    if os.path.exists(ACTUAL_INPUT_PATH):
        df_act = pd.read_excel(ACTUAL_INPUT_PATH).dropna(subset=['actual_address']).reset_index(drop=True)
        split_act = pd.DataFrame(df_act['actual_address'].apply(split_address).tolist())
        split_act.columns = ['act_street', 'act_ward', 'act_district', 'act_city']
        save_to_excel(pd.concat([df_act[['actual_address']], split_act], axis=1), ACTUAL_SPLIT_PATH)
        print(f"Created: {ACTUAL_SPLIT_PATH}")

def run_step_2_api():
    print(f"Step 2: Calling API (Workers: {MAX_WORKERS})...")
    df = pd.read_excel(INPUT_PATH).dropna(subset=['input_address']).reset_index(drop=True)
    
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        api_results = list(executor.map(call_convert_api, df['input_address'].tolist()))
    
    api_df = pd.DataFrame(api_results)
    error_count = api_df[api_df['status'] != 'success'].shape[0]
    if error_count > 0:
        print(f"⚠️  ALERT: Found {error_count} errors during API calls!")
    else:
        print("✅ Success: All API calls completed without errors.")

    new_split = pd.DataFrame(api_df['new_address'].apply(split_address).tolist())
    
    final_api_df = pd.concat([
        df[['input_address']], api_df[['new_address']], 
        new_split[['street', 'ward', 'district', 'city']], 
        api_df[['status', 'response_time']]
    ], axis=1)
    
    save_to_excel(final_api_df, API_RESULTS_PATH)
    apply_styles(API_RESULTS_PATH, "api")

def run_step_3_compare():
    print("Step 3: Comparing Results...")
    api_df = pd.read_excel(API_RESULTS_PATH)
    actual_split_df = pd.read_excel(ACTUAL_SPLIT_PATH)
    
    comp_df = pd.concat([api_df, actual_split_df], axis=1)
    
    comp_df['full_address_Match'] = comp_df.apply(
        lambda x: clean_for_compare(str(x['new_address'])) == clean_for_compare(str(x['actual_address'])), axis=1
    )
    
    for col in ['street', 'district', 'city']:
        target_col = f'act_{col}'
        comp_df[f'{col}_Match'] = comp_df.apply(
            lambda x: clean_for_compare(str(x[col])) == clean_for_compare(str(x[target_col])), axis=1
        )
    
    final_cols = [
        'input_address', 
        'new_address', 'new_street', 'new_ward', 'new_district', 'new_city',
        'actual_address', 'act_street', 'act_ward', 'act_district', 'act_city',
        'full_address_Match', 'street_Match', 'district_Match', 'city_Match'
    ]
    
    existing_cols = [c for c in final_cols if c in comp_df.columns]
    final_df = comp_df[existing_cols]

    mismatch_count = final_df[final_df['full_address_Match'] == False].shape[0]
    if mismatch_count > 0:
        print(f"❌ CHECK NEEDED: Found {mismatch_count} address mismatches in final results.")
    else:
        print("🎉 PERFECT: All addresses matched correctly!")

    save_to_excel(final_df, FINAL_RESULTS_PATH)
    apply_styles(FINAL_RESULTS_PATH, "comparison")
    print(f"🏁 Final results saved: {FINAL_RESULTS_PATH}")

    def _note_from_row(row):
        status = row.get('status', '')
        if status and status != 'success':
            return str(status)
        return ""

    v2_df = pd.DataFrame({
        'input_address': comp_df.get('input_address', ''),
        'new_address': comp_df.get('new_address', ''),
        'actual_address': comp_df.get('actual_address', ''),
        'full_address_Match': comp_df.get('full_address_Match', False),
        'street_Match': comp_df.get('street_Match', False),
        'district_Match': comp_df.get('district_Match', False),
        'city_Match': comp_df.get('city_Match', False),
        'response_time': comp_df.get('response_time', ''),
    })

    v2_df['note'] = comp_df.apply(_note_from_row, axis=1)

    save_to_excel(v2_df, FINAL_RESULTS_V2_PATH)
    apply_styles(FINAL_RESULTS_V2_PATH, "comparison")
    print(f"🏁 Final v2 results saved: {FINAL_RESULTS_V2_PATH}")