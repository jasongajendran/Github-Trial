#!/usr/bin/env python3
import sys
import pandas as pd

def load_data(excel_file, sheet_name):
	try:
		return pd.read_excel(excel_file, sheet_name=sheet_name)
	except FileNotFoundError:
		print(f"File not found: {excel_file}")
		print("Place the Excel file in the script directory and retry.")
		sys.exit(1)
	except Exception as e_excel:
		try:
			df = pd.read_csv(excel_file)
			print(f"Note: Read '{excel_file}' as CSV fallback (original Excel read error: {e_excel})")
			return df
		except Exception as e_csv:
			print(f"Failed to read '{excel_file}' as Excel ({e_excel}) or CSV ({e_csv})")
			sys.exit(1)


def clean_data(df):
	original_rows = len(df)
	date_conv_failures = 0
	if 'Date' in df.columns:
		df['Date'] = pd.to_datetime(df['Date'], errors='coerce')
		date_conv_failures = int(df['Date'].isna().sum())

	removed_amount_count = 0
	if 'Amount' in df.columns:
		amt_numeric = pd.to_numeric(df['Amount'], errors='coerce')
		amount_invalid_mask = amt_numeric.isna() | (amt_numeric < 0)
		removed_amount_count = int(amount_invalid_mask.sum())
		if removed_amount_count > 0:
			df = df.loc[~amount_invalid_mask].copy()

	if 'City' in df.columns:
		df['City'] = df['City'].astype(str).str.title()

	removed_total = original_rows - len(df)
	return df, original_rows, removed_amount_count, removed_total, date_conv_failures


def report_duplicates(df):
	dup_subset = ['Date', 'City', 'Product']
	if all(col in df.columns for col in dup_subset):
		dup_rows = df[df.duplicated(subset=dup_subset, keep=False)].sort_values(dup_subset)
		if not dup_rows.empty:
			print("\nDuplicate rows based on Date, City, and Product:")
			print(dup_rows.to_string(index=False))
		else:
			print("\nNo duplicate rows found based on Date, City, and Product.")
	else:
		missing = [c for c in dup_subset if c not in df.columns]
		print(f"\nSkipping duplicate check; missing columns: {missing}")


def print_summary(df, original_rows, removed_amount_count, removed_total, date_conv_failures):
	print(f"Original rows: {original_rows}")
	print(f"Rows removed due to Amount negative or null: {removed_amount_count}")
	print(f"Rows removed total: {removed_total}")
	if date_conv_failures:
		print(f"Date conversion failures (NaT after conversion): {date_conv_failures}")

	print("\nFirst 5 rows after cleaning:")
	print(df.head(5).to_string(index=False))

	print("\nColumn names and data types after cleaning:")
	for col, dtype in df.dtypes.items():
		print(f"{col}: {dtype}")

	print(f"\nTotal rows after cleaning: {len(df)}")


def main():
	excel_file = "sales_data.xlsx"
	sheet = "Transactions"
	df = load_data(excel_file, sheet)
	df, original_rows, removed_amount_count, removed_total, date_conv_failures = clean_data(df)
	print_summary(df, original_rows, removed_amount_count, removed_total, date_conv_failures)
	report_duplicates(df)

if __name__ == "__main__":
	main()
