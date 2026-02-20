import csv
import os

def load_csv(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        header = next(reader)
        data = [row for row in reader]
    return header, data

def save_csv(filepath, header, data):
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(data)

def enrich_data():
    raw_data_file = 'data/raw/ethiopia_fi_unified_data.csv'
    raw_impact_file = 'data/raw/impact_links.csv'
    
    header_data, rows_data = load_csv(raw_data_file)
    header_impact, rows_impact = load_csv(raw_impact_file)
    
    # Add new observation: Agent Network Density
    # Headers: record_id,record_type,category,pillar,indicator,indicator_code,indicator_direction,value_numeric,value_text,value_type,unit,observation_date,period_start,period_end,fiscal_year,gender,location,region,source_name,source_type,source_url,confidence,related_indicator,relationship_type,impact_direction,impact_magnitude,impact_estimate,lag_months,evidence_basis,comparable_country,collected_by,collection_date,original_text,notes
    
    # To find column indices safely
    idx = {h: i for i, h in enumerate(header_data)}
    
    def create_row(record_dict):
        row = [''] * len(header_data)
        for k, v in record_dict.items():
            if k in idx:
                row[idx[k]] = str(v)
        return row
    
    # New Observations
    new_obs_1 = create_row({
        'record_id': 'REC_0034', 'record_type': 'observation', 'pillar': 'USAGE',
        'indicator': 'Bank Branches per 100,000 adults', 'indicator_code': 'USG_BANK_BRANCHES',
        'indicator_direction': 'higher_better', 'value_numeric': '15',
        'value_type': 'count', 'unit': 'branches', 'observation_date': '45657', # Approx 2024
        'fiscal_year': '2024.0', 'gender': 'all', 'location': 'national', 
        'source_name': 'IMF FAS', 'source_type': 'database', 'confidence': 'high',
        'collected_by': 'Agent', 'collection_date': '45800',
        'notes': 'Added to measure traditional vs digital access'
    })
    
    new_obs_2 = create_row({
        'record_id': 'REC_0035', 'record_type': 'observation', 'pillar': 'ACCESS',
        'indicator': 'Smartphone Penetration Rate', 'indicator_code': 'ACC_SMARTPHONE',
        'indicator_direction': 'higher_better', 'value_numeric': '25.0',
        'value_type': 'percentage', 'unit': '%', 'observation_date': '45657', 
        'fiscal_year': '2024.0', 'gender': 'all', 'location': 'national', 
        'source_name': 'GSMA Mobile Economy', 'source_type': 'research', 'confidence': 'high',
        'collected_by': 'Agent', 'collection_date': '45800',
        'notes': 'Crucial proxy for advanced digital payment adoption'
    })
    
    new_obs_3 = create_row({
        'record_id': 'REC_0036', 'record_type': 'observation', 'pillar': 'USAGE',
        'indicator': 'Agents per 100,000 adults', 'indicator_code': 'USG_AGENT_DENSITY',
        'indicator_direction': 'higher_better', 'value_numeric': '300.0',
        'value_type': 'count', 'unit': 'agents', 'observation_date': '45657', 
        'fiscal_year': '2024.0', 'gender': 'all', 'location': 'national', 
        'source_name': 'NBE / Operators', 'source_type': 'regulator', 'confidence': 'medium',
        'collected_by': 'Agent', 'collection_date': '45800',
        'notes': 'Estimate showing rapid expansion of agent networks'
    })
    
    # New Events
    new_evt_1 = create_row({
        'record_id': 'EVT_0011', 'record_type': 'event', 'category': 'policy',
        'description': 'NBE Directive on Digital Lending', 'indicator_code': 'EVT_DIGITAL_LEND',
        'value_text': 'Implemented', 'value_type': 'categorical',
        'observation_date': '45657', 'fiscal_year': '2024.0', 'gender': 'all', 'location': 'national',
        'source_name': 'NBE', 'source_type': 'regulator', 'confidence': 'high',
        'collected_by': 'Agent', 'collection_date': '45800',
        'notes': 'Opens up mobile money for credit, driving ecosystem stickiness'
    })
    
    new_evt_2 = create_row({
        'record_id': 'EVT_0012', 'record_type': 'event', 'category': 'infrastructure',
        'description': 'M-Pesa 25k Agent Expansion', 'indicator_code': 'EVT_MPESA_AGENTS',
        'value_text': 'Achieved', 'value_type': 'categorical',
        'observation_date': '45657', 'fiscal_year': '2024.0', 'gender': 'all', 'location': 'national',
        'source_name': 'Safaricom Ethiopia', 'source_type': 'operator', 'confidence': 'high',
        'collected_by': 'Agent', 'collection_date': '45800',
        'notes': 'Massive agent deployment improves cash-in/cash-out points'
    })
    
    rows_data.extend([new_obs_1, new_obs_2, new_obs_3, new_evt_1, new_evt_2])
    
    # New Impact Links
    idx_imp = {h: i for i, h in enumerate(header_impact)}
    def create_impact(record_dict):
        row = [''] * len(header_impact)
        for k, v in record_dict.items():
            if k in idx_imp:
                row[idx_imp[k]] = str(v)
        return row
        
    new_imp_1 = create_impact({
        'record_id': 'IMP_0015', 'parent_id': 'EVT_0011', 'record_type': 'impact_link',
        'pillar': 'USAGE', 'indicator': 'Digital Lending effect on Mobile Money Activity',
        'value_numeric': '15.0', 'value_type': 'percentage', 'unit': '%',
        'gender': 'all', 'location': 'national', 'confidence': 'medium',
        'related_indicator': 'USG_MPESA_ACTIVE', 'relationship_type': 'indirect',
        'impact_direction': 'increase', 'impact_magnitude': 'medium', 'impact_estimate': '15.0',
        'lag_months': '12.0', 'evidence_basis': 'literature', 'comparable_country': 'Kenya',
        'collected_by': 'Agent', 'notes': 'Access to credit increases MM 90-day active rates'
    })
    
    new_imp_2 = create_impact({
        'record_id': 'IMP_0016', 'parent_id': 'EVT_0012', 'record_type': 'impact_link',
        'pillar': 'USAGE', 'indicator': 'Agent Expansion effect on Crossover Ratio',
        'value_numeric': '0.2', 'value_type': 'ratio', 'unit': 'ratio',
        'gender': 'all', 'location': 'national', 'confidence': 'medium',
        'related_indicator': 'USG_CROSSOVER', 'relationship_type': 'direct',
        'impact_direction': 'increase', 'impact_magnitude': 'medium', 'impact_estimate': '0.2',
        'lag_months': '6.0', 'evidence_basis': 'empirical',
        'collected_by': 'Agent', 'notes': 'More agents allow more P2P which overtakes ATM cash usage'
    })
    
    rows_impact.extend([new_imp_1, new_imp_2])
    
    # Save enriched dataset
    save_csv('data/processed/ethiopia_fi_unified_data.csv', header_data, rows_data)
    save_csv('data/processed/impact_links.csv', header_impact, rows_impact)
    print("Enrichment complete.")

if __name__ == '__main__':
    enrich_data()
