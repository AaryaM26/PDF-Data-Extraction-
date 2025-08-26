
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Precise Layout Preserving PDF Text Extractor
Maintains exact positioning, lines, spacing, and visual structure
"""

import os
import re
from typing import List, Dict, Tuple


def extract_with_pdfplumber_precise(pdf_path: str) -> str:
    """
    Use pdfplumber with character-level extraction for precise layout
    """
    try:
        import pdfplumber
        
        all_pages = []
        
        with pdfplumber.open(pdf_path) as pdf:
            for page_num, page in enumerate(pdf.pages):
                all_pages.append(f"\n{'='*80}")
                all_pages.append(f"PAGE {page_num + 1}")
                all_pages.append('='*80)
                
                # Extract characters with positions
                chars = page.chars
                if chars:
                    positioned_text = reconstruct_from_chars(chars)
                    # all_pages.append(positioned_text)
                
                # Also extract with layout preservation
                text_layout = page.extract_text(layout=True)
                if text_layout:
                    all_pages.append(f"\n{'-'*60}")
                    all_pages.append("LAYOUT PRESERVED TEXT:")
                    all_pages.append('-'*60)
                    all_pages.append(text_layout)
                
                # Extract tables with exact formatting
                tables = page.extract_tables()
                if tables:
                    all_pages.append(f"\n{'-'*60}")
                    all_pages.append("TABLES:")
                    all_pages.append('-'*60)
                    
                    for i, table in enumerate(tables):
                        all_pages.append(f"\nTable {i+1}:")
                        formatted_table = format_table_exact(table)
                        all_pages.append(formatted_table)
        
        return '\n'.join(all_pages)
        
    except ImportError:
        return "pdfplumber not installed. Run: pip install pdfplumber"
    except Exception as e:
        return f"Error: {str(e)}"

def reconstruct_from_chars(chars: List[Dict]) -> str:
    """
    Reconstruct text from individual character positions
    """
    # Group characters by line (similar y coordinates)
    lines = {}
    
    for char in chars:
        y = round(char['y0'])  # Round to group characters on same line
        if y not in lines:
            lines[y] = []
        lines[y].append(char)
    
    # Sort lines by y coordinate (top to bottom)
    sorted_lines = []
    for y in sorted(lines.keys(), reverse=True):  # Reverse because PDF coordinates start from bottom
        # Sort characters in line by x coordinate (left to right)
        line_chars = sorted(lines[y], key=lambda c: c['x0'])
        
        # Reconstruct line with proper spacing
        line_text = ""
        last_x = 0
        
        for char in line_chars:
            # Calculate spacing between characters
            if last_x > 0:
                gap = char['x0'] - last_x
                spaces = max(0, int(gap / 6))  # Approximate character width
                line_text += ' ' * spaces
            
            line_text += char['text']
            last_x = char['x1']
        
        sorted_lines.append(line_text.rstrip())
    
    return '\n'.join(sorted_lines)

def format_table_exact(table: List[List]) -> str:
    """
    Format table maintaining exact spacing and alignment
    """
    if not table:
        return ""
    
    # Calculate column widths
    col_widths = []
    for row in table:
        for i, cell in enumerate(row or []):
            cell_text = str(cell or "").strip()
            while len(col_widths) <= i:
                col_widths.append(0)
            col_widths[i] = max(col_widths[i], len(cell_text))
    
    # Format rows
    formatted_rows = []
    for row in table:
        if row:
            formatted_cells = []
            for i, cell in enumerate(row):
                cell_text = str(cell or "").strip()
                # Right align numbers, left align text
                if cell_text.replace(',', '').replace('.', '').replace('-', '').isdigit():
                    formatted_cells.append(f"{cell_text:>{col_widths[i]}}")
                else:
                    formatted_cells.append(f"{cell_text:<{col_widths[i]}}")
            
            formatted_rows.append(" | ".join(formatted_cells))
    
    # Add separator lines
    separator = "-+-".join(["-" * width for width in col_widths])
    
    result = []
    result.append(separator)
    for i, row in enumerate(formatted_rows):
        result.append(row)
        if i == 0:  # Add separator after header
            result.append(separator)
    result.append(separator)
    
    return '\n'.join(result)



# Main function to test all methods
def main():
    """
    Test all extraction methods on your PDF
    """
    pdf_path = "delta-185-195.pdf"  # Your PDF file
    
    if not os.path.exists(pdf_path):
        print(f"PDF file not found: {pdf_path}")
        print("Please update the pdf_path variable with the correct path to your PDF file")
        return
    
    print("Testing precise layout extraction methods...")
    

    
    # Method 2: pdfplumber with character-level precision
    print("\\n2. Extracting with pdfplumber (character precision)...")
    result2 = extract_with_pdfplumber_precise(pdf_path)
    with open('layout_only_output_pdfplumber_precise.txt', 'w', encoding='utf-8') as f:
        f.write(result2)
    
    
    print("\\nExtraction complete! Check the output files:")
    print("- output_pdfplumber_precise.txt") 
    

if __name__ == "__main__":
    main()

