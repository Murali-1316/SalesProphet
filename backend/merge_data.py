import sys
import pandas as pd
import json
import os

def main():
    excel_path = sys.argv[1]

    # Try to load existing data or start fresh
    if os.path.exists('cement_sales_data.json'):
        with open('cement_sales_data.json', 'r') as f:
            base_data = json.load(f)
        base_df = pd.DataFrame(base_data)
    else:
        base_df = pd.DataFrame(columns=['date', 'sales'])

    upload_df = pd.read_excel(excel_path)

    if upload_df['date'].dtype != 'int64':
        upload_df['date'] = pd.to_datetime(upload_df['date']).astype('int64') // 10**6

    combined_df = pd.concat([base_df, upload_df], ignore_index=True)
    combined_df = combined_df.drop_duplicates()

    combined_df.to_json('cement_sales_data.json', orient='records')
    print(json.dumps({'message': 'Success', 'rows': len(combined_df)}))


if __name__ == '__main__':
    main()
