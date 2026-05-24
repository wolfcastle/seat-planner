"""
Script to convert raw Bloom ticketing system CSV into a consolidated graduate CSV.

Takes the raw ticketing output and converts it to:
- 1 row per graduate
- Extracts info from "Additional Info" field
- Counts total number of tickets per graduate
- Extracts dietary requests and seating preferences
"""

import pandas as pd
import csv
import argparse
from pathlib import Path


def parse_additional_info(info_str):
    """
    Parse the Additional Info field which contains pipe-separated key-value pairs.
    
    Returns a dict with extracted fields:
    - graduate_name
    - dietary_requests
    - grad_to_sit_by
    - purchaser_name
    - comments
    """
    result = {
        'graduate_name': None,
        'dietary_requests': None,
        'grad_to_sit_by': None,
        'purchaser_name': None,
        'comments': None
    }
    
    if not info_str or pd.isna(info_str):
        return result
    
    # Split by pipe and process each field
    pairs = info_str.split('|')
    
    for pair in pairs:
        pair = pair.strip()
        if not pair:
            continue
            
        # Handle different field name variations
        if pair.startswith("Graduate's Name:"):
            result['graduate_name'] = pair.replace("Graduate's Name:", "").strip()
        elif pair.startswith("Purchaser's Name:"):
            result['purchaser_name'] = pair.replace("Purchaser's Name:", "").strip()
        elif pair.startswith("Dietary Special Requests:"):
            result['dietary_requests'] = pair.replace("Dietary Special Requests:", "").strip()
        elif pair.startswith("Dietary Restrictions:"):
            result['dietary_requests'] = pair.replace("Dietary Restrictions:", "").strip()
        elif pair.startswith("Fellow Graduate You Wish to Sit By:"):
            result['grad_to_sit_by'] = pair.replace("Fellow Graduate You Wish to Sit By:", "").strip()
        elif pair.startswith("Full Name of Graduate You Wish to Sit By:"):
            result['grad_to_sit_by'] = pair.replace("Full Name of Graduate You Wish to Sit By:", "").strip()
        elif pair.startswith("The full name of up to 3 graduates you would like to be seated near:"):
            result['grad_to_sit_by'] = pair.replace("The full name of up to 3 graduates you would like to be seated near:", "").strip()
        elif pair.startswith("Comments:"):
            result['comments'] = pair.replace("Comments:", "").strip()
    
    return result


def process_bloom_csv(input_csv_path, output_csv_path):
    """
    Convert Bloom ticketing CSV to consolidated graduate CSV.
    
    Args:
        input_csv_path: Path to the raw Bloom CSV file
        output_csv_path: Path to write the output CSV file
    """
    # Read the CSV file, skipping the "--- TICKETS ---" header line
    df = pd.read_csv(input_csv_path, skiprows=1)
    
    print(f"Loaded {len(df)} rows from {input_csv_path}")
    print(f"Columns: {df.columns.tolist()}")
    
    # Parse the Additional Info field
    parsed_data = []
    for idx, row in df.iterrows():
        parsed = parse_additional_info(row['Additional Info'])
        parsed['ticket_type'] = row['Ticket Type']
        parsed['ticket_id'] = row['Ticket ID']
        
        # Normalize ticket type: combine child/infant banquet with regular banquet
        ticket_type_normalized = row['Ticket Type']
        if ticket_type_normalized in ['Child (3-10 years) Banquet and Program', 'Infant (0-2 years) Banquet and Program']:
            ticket_type_normalized = 'Banquet and Program'
        parsed['ticket_type_normalized'] = ticket_type_normalized
        
        # If no graduate name found in Additional Info, use Buyer Name as fallback
        if parsed['graduate_name'] is None:
            parsed['graduate_name'] = row['Buyer Name']
        
        # If no purchaser name found in Additional Info, use Buyer Name
        if parsed['purchaser_name'] is None:
            parsed['purchaser_name'] = row['Buyer Name']
        
        parsed_data.append(parsed)
    
    # Create a temporary dataframe to work with
    temp_df = pd.DataFrame(parsed_data)
    
    # Group by graduate name and normalized ticket type
    aggregated = []
    for (grad_name, ticket_type_norm), group in temp_df.groupby(['graduate_name', 'ticket_type_normalized']):
        # Count tickets for this graduate
        num_tickets = len(group)
        
        # Get ticket type (should be consistent within a group, but take the first)
        ticket_type = group['ticket_type'].iloc[0]
        
        # Get dietary requests (take first non-null value, or join if multiple exist)
        dietary = group['dietary_requests'].dropna().unique()
        dietary_str = "; ".join(dietary) if len(dietary) > 0 else None
        
        # Get grad to sit by (take first non-null value)
        grad_to_sit_by = group['grad_to_sit_by'].dropna().iloc[0] if len(group['grad_to_sit_by'].dropna()) > 0 else None
        
        # Get comments (join all unique non-null comments)
        comments = group['comments'].dropna().unique()
        comments_str = " | ".join(comments) if len(comments) > 0 else None
        
        # Get purchaser name (should be consistent, but take the first)
        purchaser_name = group['purchaser_name'].iloc[0]
        
        aggregated.append({
            'Graduate Name': grad_name,
            'Number of Tickets': num_tickets,
            'Ticket Type': ticket_type_norm,
            'Dietary Requests': dietary_str,
            'Grad to Sit By': grad_to_sit_by,
            'Comments': comments_str,
            'Buyer Name': purchaser_name
        })
    
    # Create output dataframe
    output_df = pd.DataFrame(aggregated)
    
    # Sort by graduate name for easier reading
    output_df = output_df.sort_values('Graduate Name').reset_index(drop=True)
    
    # Write to CSV
    output_df.to_csv(output_csv_path, index=False)
    
    print(f"\nSuccessfully converted to {output_csv_path}")
    print(f"Total unique graduates: {len(output_df)}")
    print(f"\nFirst few rows:")
    print(output_df.head(10))
    
    return output_df


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Convert raw Bloom ticketing system CSV into a consolidated graduate CSV"
    )
    parser.add_argument(
        "input_csv",
        help="Path to the raw Bloom CSV file"
    )
    parser.add_argument(
        "output_csv",
        help="Path to write the output CSV file"
    )
    
    args = parser.parse_args()
    
    input_file = Path(args.input_csv)
    output_file = Path(args.output_csv)
    
    if not input_file.exists():
        print(f"Error: Input file not found: {input_file}")
        exit(1)
    
    # Process the file
    result_df = process_bloom_csv(str(input_file), str(output_file))
