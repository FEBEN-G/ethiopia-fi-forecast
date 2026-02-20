import zipfile
import xml.etree.ElementTree as ET
import csv
import sys
import os

def parse_xlsx(filename):
    with zipfile.ZipFile(filename, 'r') as z:
        shared_strings = []
        if 'xl/sharedStrings.xml' in z.namelist():
            root = ET.fromstring(z.read('xl/sharedStrings.xml'))
            namespace = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
            for si in root.findall(f'{namespace}si'):
                t = si.find(f'{namespace}t')
                if t is not None:
                    shared_strings.append(t.text)
                else:
                    shared_strings.append('')
        
        # Parse all worksheets
        member_names = [m for m in z.namelist() if m.startswith('xl/worksheets/shell') or m.startswith('xl/worksheets/sheet')]
        for i, member in enumerate(member_names):
            root = ET.fromstring(z.read(member))
            namespace = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
            rows = []
            for row in root.findall(f'.//{namespace}row'):
                row_data = []
                col_idx = 0
                for c in row.findall(f'{namespace}c'):
                    cell_ref = c.get('r')
                    if cell_ref:
                        col_char = "".join([ch for ch in cell_ref if ch.isalpha()])
                        c_idx = 0
                        for ch in col_char:
                            c_idx = c_idx * 26 + (ord(ch) - ord('A') + 1)
                        c_idx -= 1
                        while col_idx < c_idx:
                            row_data.append('')
                            col_idx += 1
                            
                    v = c.find(f'{namespace}v')
                    if v is not None:
                        value = v.text
                        if c.get('t') == 's':
                            value = shared_strings[int(value)]
                        elif c.get('t') == 'b':
                            value = 'True' if value == '1' else 'False'
                        row_data.append(value)
                    else:
                        row_data.append('')
                    col_idx += 1
                rows.append(row_data)
            
            # File name mapping
            if 'unified_data' in filename:
                if i == 0:
                    out_name = 'data/raw/ethiopia_fi_unified_data.csv'
                elif i == 1:
                    out_name = 'data/raw/impact_links.csv'
                else:
                    out_name = f'data/raw/unified_data_sheet{i+1}.csv'
            else:
                out_name = f'data/raw/{os.path.basename(filename).replace(".xlsx", "")}_sheet{i+1}.csv'
                
            print(f"Writing {len(rows)} rows to {out_name}")
            with open(out_name, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerows(rows)

if __name__ == '__main__':
    parse_xlsx('data/raw/Additional Data Points Guide.xlsx')
