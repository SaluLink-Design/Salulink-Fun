"""
Authi 1.0 - Respiratory System Treatment Mapping Model

This model maps respiratory system conditions to their corresponding 
diagnostic and ongoing management treatment baskets based on Prescribed Minimum Benefits.
"""

import csv
import json
from typing import Dict, List, Optional, Union
from dataclasses import dataclass, asdict
from pathlib import Path


@dataclass
class Procedure:
    """Represents a medical procedure or test"""
    description: str
    code: str
    coverage_count: int
    specialist_coverage: Optional[int] = None


@dataclass
class TreatmentBasket:
    """Represents either a diagnostic or ongoing management basket"""
    procedures: List[Procedure]
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for JSON serialization"""
        return {
            'procedures': [asdict(proc) for proc in self.procedures]
        }


@dataclass
class Condition:
    """Represents a respiratory condition with its treatment baskets"""
    name: str
    icd_codes: List[str]
    descriptions: List[str]
    diagnostic_basket: TreatmentBasket
    ongoing_management_basket: TreatmentBasket
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for JSON serialization"""
        return {
            'name': self.name,
            'icd_codes': self.icd_codes,
            'descriptions': self.descriptions,
            'diagnostic_basket': self.diagnostic_basket.to_dict(),
            'ongoing_management_basket': self.ongoing_management_basket.to_dict()
        }


class AuthiModel:
    """
    Authi 1.0 - Main model class for mapping respiratory conditions to treatment baskets
    """
    
    def __init__(self):
        self.conditions: Dict[str, Condition] = {}
        self.conditions_file_path = None
        self.treatment_file_path = None
    
    def load_data(self, conditions_file: str, treatment_file: str) -> None:
        """
        Load and parse the conditions and treatment data from CSV files
        
        Args:
            conditions_file: Path to the conditions CSV file
            treatment_file: Path to the treatment CSV file
        """
        self.conditions_file_path = conditions_file
        self.treatment_file_path = treatment_file
        
        # Load conditions data
        conditions_data = self._load_conditions(conditions_file)
        
        # Load treatment data
        treatment_data = self._load_treatments(treatment_file)
        
        # Map conditions to treatments
        self._map_conditions_to_treatments(conditions_data, treatment_data)
    
    def _load_conditions(self, file_path: str) -> Dict[str, Dict]:
        """Load conditions data from CSV file"""
        conditions_data = {}
        
        with open(file_path, 'r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                condition_name = row['CHRONIC CONDITIONS'].strip()
                icd_code = row['ICD10 Code'].strip()
                description = row['ICD10 Description'].strip()
                
                if condition_name not in conditions_data:
                    conditions_data[condition_name] = {
                        'icd_codes': [],
                        'descriptions': []
                    }
                
                conditions_data[condition_name]['icd_codes'].append(icd_code)
                conditions_data[condition_name]['descriptions'].append(description)
        
        return conditions_data
    
    def _load_treatments(self, file_path: str) -> Dict[str, Dict]:
        """Load treatment data from CSV file"""
        treatment_data = {}
        
        with open(file_path, 'r', encoding='utf-8') as file:
            lines = file.readlines()
            
            # Process data starting from line 3 (skip headers)
            i = 2
            while i < len(lines):
                line = lines[i].strip()
                if not line:
                    i += 1
                    continue
                
                # Handle multi-line entries by collecting all related lines
                entry_lines = [line]
                j = i + 1
                
                # Collect continuation lines (lines that don't start with a condition name)
                while j < len(lines):
                    next_line = lines[j].strip()
                    if not next_line:
                        break
                    
                    # Check if this line starts a new entry (has a condition name in first column)
                    parts = next_line.split(',', 1)
                    if parts[0].strip() and parts[0].strip() in ['Asthma', 'Bronchiectasis', 'Chronic obstructive pulmonary disease (COPD)']:
                        break
                    
                    entry_lines.append(next_line)
                    j += 1
                
                # Combine all lines for this entry
                combined_line = ' '.join(entry_lines)
                
                # Parse the combined line
                parts = self._parse_csv_line(combined_line)
                
                if len(parts) >= 8 and parts[0]:  # Valid entry
                    condition_name = parts[0].strip()
                    
                    # Initialize condition if not exists
                    if condition_name not in treatment_data:
                        treatment_data[condition_name] = {
                            'diagnostic': [],
                            'ongoing_management': []
                        }
                    
                    # Parse diagnostic basket data
                    if parts[1] and parts[2] and parts[3]:  # Description, Code, Coverage
                        diagnostic_proc = Procedure(
                            description=parts[1],
                            code=parts[2],
                            coverage_count=int(parts[3]) if parts[3].isdigit() else 0
                        )
                        treatment_data[condition_name]['diagnostic'].append(diagnostic_proc)
                    
                    # Parse ongoing management basket data
                    if parts[4] and parts[5] and parts[6]:  # Description, Code, Coverage
                        specialist_coverage = int(parts[7]) if len(parts) > 7 and parts[7].isdigit() else None
                        ongoing_proc = Procedure(
                            description=parts[4],
                            code=parts[5],
                            coverage_count=int(parts[6]) if parts[6].isdigit() else 0,
                            specialist_coverage=specialist_coverage
                        )
                        treatment_data[condition_name]['ongoing_management'].append(ongoing_proc)
                
                i = j  # Move to next entry
        
        return treatment_data
    
    def _parse_csv_line(self, line: str) -> List[str]:
        """Parse a CSV line handling quoted fields and complex structures"""
        parts = []
        current_part = ""
        in_quotes = False
        i = 0
        
        while i < len(line):
            char = line[i]
            
            if char == '"':
                in_quotes = not in_quotes
            elif char == ',' and not in_quotes:
                parts.append(current_part.strip())
                current_part = ""
            else:
                current_part += char
            
            i += 1
        
        # Add the last part
        parts.append(current_part.strip())
        
        return parts
    
    def _map_conditions_to_treatments(self, conditions_data: Dict, treatment_data: Dict) -> None:
        """Map conditions to their corresponding treatment baskets"""
        
        # Create a mapping for condition name variations
        condition_mapping = {
            'Chronic Obstructive Pulmonary Disease': 'Chronic obstructive pulmonary disease (COPD)'
        }
        
        for condition_name, condition_info in conditions_data.items():
            # Try to find matching treatment data
            treatment_key = condition_name
            if condition_name not in treatment_data:
                # Try alternative names
                if condition_name in condition_mapping:
                    alt_name = condition_mapping[condition_name]
                    if alt_name in treatment_data:
                        treatment_key = alt_name
            
            # Get treatment data for this condition
            treatment_info = treatment_data.get(treatment_key, {
                'diagnostic': [],
                'ongoing_management': []
            })
            
            # Create treatment baskets
            diagnostic_basket = TreatmentBasket(procedures=treatment_info['diagnostic'])
            ongoing_management_basket = TreatmentBasket(procedures=treatment_info['ongoing_management'])
            
            # Create condition object
            condition = Condition(
                name=condition_name,
                icd_codes=condition_info['icd_codes'],
                descriptions=condition_info['descriptions'],
                diagnostic_basket=diagnostic_basket,
                ongoing_management_basket=ongoing_management_basket
            )
            
            self.conditions[condition_name] = condition
    
    def query_condition(self, condition_name: str) -> Optional[Dict]:
        """
        Query treatment information for a specific condition
        
        Args:
            condition_name: Name of the condition to query
            
        Returns:
            Dictionary containing condition information and treatment baskets
        """
        # Common abbreviations and variations
        condition_variations = {
            'copd': 'Chronic Obstructive Pulmonary Disease',
            'chronic obstructive pulmonary disease': 'Chronic Obstructive Pulmonary Disease',
            'chronic obstructive pulmonary disease (copd)': 'Chronic Obstructive Pulmonary Disease'
        }
        
        # Normalize input
        normalized_input = condition_name.lower().strip()
        
        # Try exact match first
        if condition_name in self.conditions:
            return self.conditions[condition_name].to_dict()
        
        # Try normalized variations
        if normalized_input in condition_variations:
            actual_name = condition_variations[normalized_input]
            if actual_name in self.conditions:
                return self.conditions[actual_name].to_dict()
        
        # Try case-insensitive match
        for name, condition in self.conditions.items():
            if name.lower() == condition_name.lower():
                return condition.to_dict()
        
        # Try partial match
        for name, condition in self.conditions.items():
            if condition_name.lower() in name.lower() or name.lower() in condition_name.lower():
                return condition.to_dict()
        
        return None
    
    def list_conditions(self) -> List[str]:
        """Get list of all available conditions"""
        return list(self.conditions.keys())
    
    def get_condition_summary(self, condition_name: str) -> Optional[str]:
        """
        Get a formatted summary of a condition's treatment information
        
        Args:
            condition_name: Name of the condition
            
        Returns:
            Formatted string summary
        """
        condition_data = self.query_condition(condition_name)
        if not condition_data:
            return f"Condition '{condition_name}' not found."
        
        summary = f"\n=== {condition_data['name'].upper()} ===\n"
        
        # ICD Codes and Descriptions
        summary += "\nICD-10 Codes and Descriptions:\n"
        for i, (code, desc) in enumerate(zip(condition_data['icd_codes'], condition_data['descriptions']), 1):
            summary += f"  {i}. {code}: {desc}\n"
        
        # Diagnostic Basket
        summary += "\n--- DIAGNOSTIC BASKET ---\n"
        if condition_data['diagnostic_basket']['procedures']:
            for i, proc in enumerate(condition_data['diagnostic_basket']['procedures'], 1):
                summary += f"  {i}. {proc['description']}\n"
                summary += f"     Code: {proc['code']}\n"
                summary += f"     Coverage: {proc['coverage_count']} procedure(s)\n"
                if proc.get('specialist_coverage'):
                    summary += f"     Specialist Coverage: {proc['specialist_coverage']} per year\n"
                summary += "\n"
        else:
            summary += "  No diagnostic procedures specified.\n"
        
        # Ongoing Management Basket
        summary += "\n--- ONGOING MANAGEMENT BASKET ---\n"
        if condition_data['ongoing_management_basket']['procedures']:
            for i, proc in enumerate(condition_data['ongoing_management_basket']['procedures'], 1):
                summary += f"  {i}. {proc['description']}\n"
                summary += f"     Code: {proc['code']}\n"
                summary += f"     Coverage: {proc['coverage_count']} procedure(s)\n"
                if proc.get('specialist_coverage'):
                    summary += f"     Specialist Coverage: {proc['specialist_coverage']} per year\n"
                summary += "\n"
        else:
            summary += "  No ongoing management procedures specified.\n"
        
        return summary
    
    def export_data(self, output_file: str) -> None:
        """Export the complete dataset to a JSON file"""
        export_data = {
            'conditions': {name: condition.to_dict() for name, condition in self.conditions.items()},
            'metadata': {
                'total_conditions': len(self.conditions),
                'source_files': {
                    'conditions': self.conditions_file_path,
                    'treatments': self.treatment_file_path
                }
            }
        }
        
        with open(output_file, 'w', encoding='utf-8') as file:
            json.dump(export_data, file, indent=2, ensure_ascii=False)
    
    def get_statistics(self) -> Dict:
        """Get statistics about the loaded data"""
        total_procedures = 0
        total_diagnostic_procedures = 0
        total_ongoing_procedures = 0
        
        for condition in self.conditions.values():
            diagnostic_count = len(condition.diagnostic_basket.procedures)
            ongoing_count = len(condition.ongoing_management_basket.procedures)
            
            total_diagnostic_procedures += diagnostic_count
            total_ongoing_procedures += ongoing_count
            total_procedures += diagnostic_count + ongoing_count
        
        return {
            'total_conditions': len(self.conditions),
            'total_procedures': total_procedures,
            'total_diagnostic_procedures': total_diagnostic_procedures,
            'total_ongoing_management_procedures': total_ongoing_procedures,
            'average_procedures_per_condition': total_procedures / len(self.conditions) if self.conditions else 0
        }


def main():
    """Main function to demonstrate Authi 1.0 functionality"""
    # Initialize the model
    authi = AuthiModel()
    
    # Load data from CSV files
    conditions_file = "Respiratory System Condtions.csv"
    treatment_file = "Respiratory System Treatment.csv .csv"
    
    try:
        authi.load_data(conditions_file, treatment_file)
        print("✅ Authi 1.0 initialized successfully!")
        
        # Display statistics
        stats = authi.get_statistics()
        print(f"\n📊 Dataset Statistics:")
        print(f"   Total Conditions: {stats['total_conditions']}")
        print(f"   Total Procedures: {stats['total_procedures']}")
        print(f"   Diagnostic Procedures: {stats['total_diagnostic_procedures']}")
        print(f"   Ongoing Management Procedures: {stats['total_ongoing_management_procedures']}")
        
        # List available conditions
        print(f"\n📋 Available Conditions:")
        for condition in authi.list_conditions():
            print(f"   • {condition}")
        
        # Example queries
        print(f"\n🔍 Example Queries:")
        example_conditions = ["Asthma", "Bronchiectasis", "COPD"]
        
        for condition in example_conditions:
            if condition in authi.list_conditions():
                summary = authi.get_condition_summary(condition)
                print(summary)
        
        # Export data
        authi.export_data("authi_export.json")
        print("💾 Data exported to 'authi_export.json'")
        
    except FileNotFoundError as e:
        print(f"❌ Error: Could not find file - {e}")
    except Exception as e:
        print(f"❌ Error: {e}")


if __name__ == "__main__":
    main()
