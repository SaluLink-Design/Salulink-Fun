#!/usr/bin/env python3
"""
SaluLink App Demo Script

This script demonstrates the key functionality of the SaluLink app
by running sample analyses and showing the complete workflow.
"""

import os
import sys
from datetime import datetime

# Add current directory to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from authi_model import AuthiModel
from clinical_bert import ClinicalBERTModel
from pdf_generator import PDFGenerator

def demo_complete_workflow():
    """Demonstrate the complete SaluLink workflow"""
    print("🏥 SaluLink Specialist Aid Documentation App - Demo")
    print("=" * 60)
    
    # Initialize models
    print("📋 Initializing models...")
    
    try:
        # Initialize Authi model
        authi = AuthiModel()
        authi.load_data("Respiratory System Condtions.csv", "Respiratory System Treatment.csv .csv")
        print("✅ Authi 1.0 initialized successfully")
        
        # Initialize ClinicalBERT model
        clinical_bert = ClinicalBERTModel()
        print("✅ ClinicalBERT model initialized successfully")
        
        # Initialize PDF generator
        pdf_generator = PDFGenerator()
        print("✅ PDF generator initialized successfully")
        
    except Exception as e:
        print(f"❌ Error initializing models: {e}")
        return
    
    # Demo clinical notes
    demo_notes = [
        {
            "note": "Patient presents with acute asthma exacerbation. History of wheezing and shortness of breath. Using albuterol inhaler. Peak flow shows improvement after bronchodilator therapy.",
            "expected": "Asthma"
        },
        {
            "note": "65-year-old patient with chronic cough and purulent sputum. CT scan shows bronchiectasis with dilated airways. Recurrent respiratory infections noted.",
            "expected": "Bronchiectasis"
        },
        {
            "note": "70-year-old smoker with COPD. FEV1/FVC ratio shows airflow limitation. Emphysema on chest X-ray. Patient on oxygen therapy at home.",
            "expected": "Chronic Obstructive Pulmonary Disease"
        }
    ]
    
    print(f"\n🔍 Running {len(demo_notes)} clinical note analyses...")
    print("=" * 60)
    
    for i, demo in enumerate(demo_notes, 1):
        print(f"\n📝 Demo Case {i}:")
        print(f"Note: {demo['note']}")
        print(f"Expected: {demo['expected']}")
        
        # Analyze with ClinicalBERT
        detected_condition = clinical_bert.detect_condition(demo['note'])
        print(f"Detected: {detected_condition}")
        
        if detected_condition:
            # Get condition data from Authi
            condition_data = authi.query_condition(detected_condition)
            
            if condition_data:
                print(f"✅ Found {len(condition_data['icd_codes'])} ICD-10 codes")
                print(f"✅ Found {len(condition_data['diagnostic_basket']['procedures'])} diagnostic procedures")
                print(f"✅ Found {len(condition_data['ongoing_management_basket']['procedures'])} ongoing management procedures")
                
                # Show first ICD code as example
                if condition_data['icd_codes']:
                    print(f"   Example ICD-10: {condition_data['icd_codes'][0]} - {condition_data['descriptions'][0]}")
                
                # Show first diagnostic procedure as example
                if condition_data['diagnostic_basket']['procedures']:
                    proc = condition_data['diagnostic_basket']['procedures'][0]
                    print(f"   Example Diagnostic: {proc['description']} ({proc['code']})")
                
                # Show first ongoing management procedure as example
                if condition_data['ongoing_management_basket']['procedures']:
                    proc = condition_data['ongoing_management_basket']['procedures'][0]
                    print(f"   Example Ongoing: {proc['description']} ({proc['code']})")
            else:
                print("❌ Condition not found in Authi database")
        else:
            print("❌ No condition detected")
        
        print("-" * 40)
    
    # Demo PDF generation
    print(f"\n📄 Testing PDF generation...")
    print("=" * 60)
    
    try:
        # Use first demo case for PDF generation
        demo_data = {
            'clinical_note': demo_notes[0]['note'],
            'condition': 'Asthma',
            'icd_codes': [
                {'code': 'J45.0', 'description': 'Predominantly allergic asthma'},
                {'code': 'J45.9', 'description': 'Asthma, unspecified'}
            ],
            'treatments': {
                'diagnostic': [
                    {
                        'description': 'Flow volume test',
                        'code': '1188 or 1186',
                        'coverage_count': 1
                    }
                ],
                'ongoing': [
                    {
                        'description': 'Peak flow',
                        'code': '1192',
                        'coverage_count': 3
                    }
                ]
            },
            'evidence': {},
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        pdf_path = pdf_generator.generate_pmb_documentation(demo_data)
        print(f"✅ PDF generated successfully: {pdf_path}")
        
        # Show summary
        summary = pdf_generator.create_summary_report(demo_data)
        print("\n📋 Generated Documentation Summary:")
        print(summary)
        
    except Exception as e:
        print(f"❌ PDF generation failed: {e}")
    
    # Show Authi statistics
    print(f"\n📊 Authi 1.0 Dataset Statistics:")
    print("=" * 60)
    
    stats = authi.get_statistics()
    print(f"Total Conditions: {stats['total_conditions']}")
    print(f"Total Procedures: {stats['total_procedures']}")
    print(f"Diagnostic Procedures: {stats['total_diagnostic_procedures']}")
    print(f"Ongoing Management Procedures: {stats['total_ongoing_management_procedures']}")
    print(f"Average Procedures per Condition: {stats['average_procedures_per_condition']:.1f}")
    
    # Show available conditions
    print(f"\n📋 Available Conditions:")
    for condition in authi.list_conditions():
        print(f"  • {condition}")
    
    print(f"\n🎯 Demo Complete!")
    print("=" * 60)
    print("The SaluLink app is ready for use. Run 'streamlit run app.py' to start the web interface.")

def test_individual_components():
    """Test individual components separately"""
    print("🧪 Testing Individual Components")
    print("=" * 40)
    
    # Test ClinicalBERT
    print("\n1. Testing ClinicalBERT...")
    clinical_bert = ClinicalBERTModel()
    
    test_note = "Patient has asthma with wheezing and shortness of breath."
    detected = clinical_bert.detect_condition(test_note)
    print(f"   Input: {test_note}")
    print(f"   Detected: {detected}")
    
    if detected:
        confidence = clinical_bert.get_condition_confidence(test_note, detected)
        print(f"   Confidence: {confidence:.2f}")
    
    # Test Authi
    print("\n2. Testing Authi 1.0...")
    authi = AuthiModel()
    authi.load_data("Respiratory System Condtions.csv", "Respiratory System Treatment.csv .csv")
    
    condition_data = authi.query_condition("Asthma")
    if condition_data:
        print(f"   Found condition: {condition_data['name']}")
        print(f"   ICD codes: {len(condition_data['icd_codes'])}")
        print(f"   Diagnostic procedures: {len(condition_data['diagnostic_basket']['procedures'])}")
        print(f"   Ongoing procedures: {len(condition_data['ongoing_management_basket']['procedures'])}")
    
    # Test PDF Generator
    print("\n3. Testing PDF Generator...")
    pdf_generator = PDFGenerator()
    
    sample_data = {
        'clinical_note': "Test note",
        'condition': 'Asthma',
        'icd_codes': [{'code': 'J45.0', 'description': 'Test'}],
        'treatments': {'diagnostic': [], 'ongoing': []},
        'evidence': {},
        'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    
    try:
        pdf_path = pdf_generator.generate_pmb_documentation(sample_data)
        print(f"   PDF generated: {pdf_path}")
    except Exception as e:
        print(f"   PDF generation failed: {e}")
    
    print("\n✅ Component testing complete!")

def main():
    """Main demo function"""
    print("Running complete workflow demo...")
    demo_complete_workflow()

if __name__ == "__main__":
    main()
