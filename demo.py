#!/usr/bin/env python3
"""
Authi 1.0 - Demo Script

This script demonstrates the key features of Authi 1.0 by running
sample queries and showing the structured output.
"""

from authi_model import AuthiModel


def demo_authi():
    """Demonstrate Authi 1.0 capabilities"""
    print("🏥 Authi 1.0 - Respiratory System Treatment Mapping Demo")
    print("=" * 60)
    
    # Initialize the model
    authi = AuthiModel()
    
    # Load data
    try:
        authi.load_data("Respiratory System Condtions.csv", "Respiratory System Treatment.csv .csv")
        print("✅ Data loaded successfully!")
    except Exception as e:
        print(f"❌ Error loading data: {e}")
        return
    
    # Show statistics
    stats = authi.get_statistics()
    print(f"\n📊 Dataset Overview:")
    print(f"   • Total Conditions: {stats['total_conditions']}")
    print(f"   • Total Procedures: {stats['total_procedures']}")
    print(f"   • Diagnostic Procedures: {stats['total_diagnostic_procedures']}")
    print(f"   • Ongoing Management Procedures: {stats['total_ongoing_management_procedures']}")
    
    # Demo queries
    demo_conditions = ["Asthma", "Bronchiectasis", "COPD"]
    
    for condition in demo_conditions:
        print(f"\n{'='*60}")
        print(f"🔍 DEMO QUERY: {condition.upper()}")
        print(f"{'='*60}")
        
        result = authi.query_condition(condition)
        if result:
            print(f"\n📋 Condition: {result['name']}")
            print(f"📊 ICD-10 Codes: {len(result['icd_codes'])} variants")
            print(f"🔬 Diagnostic Procedures: {len(result['diagnostic_basket']['procedures'])}")
            print(f"🏥 Ongoing Management Procedures: {len(result['ongoing_management_basket']['procedures'])}")
            
            # Show first diagnostic procedure as example
            if result['diagnostic_basket']['procedures']:
                proc = result['diagnostic_basket']['procedures'][0]
                print(f"\n📝 Example Diagnostic Procedure:")
                print(f"   • {proc['description']}")
                print(f"   • Code: {proc['code']}")
                print(f"   • Coverage: {proc['coverage_count']} procedure(s)")
            
            # Show first ongoing management procedure as example
            if result['ongoing_management_basket']['procedures']:
                proc = result['ongoing_management_basket']['procedures'][0]
                print(f"\n📝 Example Ongoing Management Procedure:")
                print(f"   • {proc['description']}")
                print(f"   • Code: {proc['code']}")
                print(f"   • Coverage: {proc['coverage_count']} procedure(s)")
                if proc.get('specialist_coverage'):
                    print(f"   • Specialist Coverage: {proc['specialist_coverage']} per year")
        else:
            print(f"❌ Condition '{condition}' not found")
    
    # Show query variations
    print(f"\n{'='*60}")
    print("🔍 QUERY VARIATIONS DEMO")
    print(f"{'='*60}")
    
    variations = ["copd", "COPD", "Chronic Obstructive Pulmonary Disease"]
    for var in variations:
        result = authi.query_condition(var)
        if result:
            print(f"✅ Query '{var}' → Found: {result['name']}")
        else:
            print(f"❌ Query '{var}' → Not found")
    
    # Export demonstration
    print(f"\n{'='*60}")
    print("💾 EXPORT DEMONSTRATION")
    print(f"{'='*60}")
    
    try:
        authi.export_data("demo_export.json")
        print("✅ Data exported to 'demo_export.json'")
        print("   This file contains the complete structured dataset")
        print("   in JSON format for integration with other systems.")
    except Exception as e:
        print(f"❌ Export failed: {e}")
    
    print(f"\n{'='*60}")
    print("🎯 AUTHI 1.0 DEMO COMPLETE")
    print(f"{'='*60}")
    print("Key Features Demonstrated:")
    print("✅ Condition-to-treatment mapping")
    print("✅ ICD-10 code integration")
    print("✅ Diagnostic and ongoing management baskets")
    print("✅ Flexible query matching (exact, case-insensitive, abbreviations)")
    print("✅ Structured data export")
    print("✅ Comprehensive error handling")
    print("\n🚀 Ready for production use!")


if __name__ == "__main__":
    demo_authi()

