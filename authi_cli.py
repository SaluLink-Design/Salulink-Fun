#!/usr/bin/env python3
"""
Authi 1.0 - Interactive Command Line Interface

This provides an interactive interface for querying respiratory system conditions
and their corresponding treatment baskets.
"""

import sys
import os
from pathlib import Path
from authi_model import AuthiModel


class AuthiCLI:
    """Interactive command-line interface for Authi 1.0"""
    
    def __init__(self):
        self.authi = AuthiModel()
        self.loaded = False
    
    def load_data(self, conditions_file: str = None, treatment_file: str = None):
        """Load data from CSV files"""
        if not conditions_file:
            conditions_file = "Respiratory System Condtions.csv"
        if not treatment_file:
            treatment_file = "Respiratory System Treatment.csv .csv"
        
        try:
            self.authi.load_data(conditions_file, treatment_file)
            self.loaded = True
            print(f"✅ Data loaded successfully!")
            print(f"   Conditions file: {conditions_file}")
            print(f"   Treatment file: {treatment_file}")
            
            stats = self.authi.get_statistics()
            print(f"\n📊 Loaded {stats['total_conditions']} conditions with {stats['total_procedures']} total procedures")
            
        except FileNotFoundError as e:
            print(f"❌ Error: Could not find file - {e}")
            print("Make sure the CSV files are in the current directory.")
            return False
        except Exception as e:
            print(f"❌ Error loading data: {e}")
            return False
        
        return True
    
    def show_help(self):
        """Display help information"""
        help_text = """
🔍 Authi 1.0 - Respiratory System Treatment Mapping Assistant

COMMANDS:
  help, h          - Show this help message
  list, ls         - List all available conditions
  query <condition> - Get detailed treatment information for a condition
  summary <condition> - Get formatted summary for a condition
  stats            - Show dataset statistics
  export <file>    - Export data to JSON file
  reload           - Reload data from CSV files
  quit, exit, q    - Exit the application

EXAMPLES:
  query Asthma
  summary COPD
  export my_data.json
  list

For more information about a specific condition, use:
  query <condition_name>
        """
        print(help_text)
    
    def list_conditions(self):
        """List all available conditions"""
        if not self.loaded:
            print("❌ No data loaded. Use 'reload' to load data first.")
            return
        
        conditions = self.authi.list_conditions()
        print(f"\n📋 Available Conditions ({len(conditions)}):")
        print("-" * 50)
        
        for i, condition in enumerate(conditions, 1):
            print(f"  {i:2d}. {condition}")
        
        print("-" * 50)
    
    def query_condition(self, condition_name: str):
        """Query detailed information for a condition"""
        if not self.loaded:
            print("❌ No data loaded. Use 'reload' to load data first.")
            return
        
        result = self.authi.query_condition(condition_name)
        if result:
            print(f"\n🔍 Detailed Information for: {result['name']}")
            print("=" * 60)
            
            # ICD Codes
            print("\n📋 ICD-10 Codes:")
            for code, desc in zip(result['icd_codes'], result['descriptions']):
                print(f"   • {code}: {desc}")
            
            # Diagnostic Basket
            print(f"\n🔬 DIAGNOSTIC BASKET:")
            if result['diagnostic_basket']['procedures']:
                for i, proc in enumerate(result['diagnostic_basket']['procedures'], 1):
                    print(f"   {i}. {proc['description']}")
                    print(f"      Code: {proc['code']}")
                    print(f"      Coverage: {proc['coverage_count']} procedure(s)")
                    if proc.get('specialist_coverage'):
                        print(f"      Specialist Coverage: {proc['specialist_coverage']} per year")
                    print()
            else:
                print("   No diagnostic procedures specified.")
            
            # Ongoing Management Basket
            print(f"\n🏥 ONGOING MANAGEMENT BASKET:")
            if result['ongoing_management_basket']['procedures']:
                for i, proc in enumerate(result['ongoing_management_basket']['procedures'], 1):
                    print(f"   {i}. {proc['description']}")
                    print(f"      Code: {proc['code']}")
                    print(f"      Coverage: {proc['coverage_count']} procedure(s)")
                    if proc.get('specialist_coverage'):
                        print(f"      Specialist Coverage: {proc['specialist_coverage']} per year")
                    print()
            else:
                print("   No ongoing management procedures specified.")
            
        else:
            print(f"❌ Condition '{condition_name}' not found.")
            print("Use 'list' to see available conditions.")
    
    def show_summary(self, condition_name: str):
        """Show formatted summary for a condition"""
        if not self.loaded:
            print("❌ No data loaded. Use 'reload' to load data first.")
            return
        
        summary = self.authi.get_condition_summary(condition_name)
        print(summary)
    
    def show_stats(self):
        """Show dataset statistics"""
        if not self.loaded:
            print("❌ No data loaded. Use 'reload' to load data first.")
            return
        
        stats = self.authi.get_statistics()
        print(f"\n📊 Dataset Statistics:")
        print("=" * 30)
        print(f"Total Conditions: {stats['total_conditions']}")
        print(f"Total Procedures: {stats['total_procedures']}")
        print(f"Diagnostic Procedures: {stats['total_diagnostic_procedures']}")
        print(f"Ongoing Management Procedures: {stats['total_ongoing_management_procedures']}")
        print(f"Average Procedures per Condition: {stats['average_procedures_per_condition']:.1f}")
    
    def export_data(self, filename: str):
        """Export data to JSON file"""
        if not self.loaded:
            print("❌ No data loaded. Use 'reload' to load data first.")
            return
        
        try:
            self.authi.export_data(filename)
            print(f"✅ Data exported to '{filename}'")
        except Exception as e:
            print(f"❌ Error exporting data: {e}")
    
    def reload_data(self):
        """Reload data from CSV files"""
        print("🔄 Reloading data...")
        success = self.load_data()
        if success:
            print("✅ Data reloaded successfully!")
        else:
            print("❌ Failed to reload data.")
    
    def run(self):
        """Main interactive loop"""
        print("🏥 Welcome to Authi 1.0 - Respiratory System Treatment Mapping Assistant")
        print("=" * 70)
        
        # Try to load data automatically
        if not self.load_data():
            print("\n⚠️  Could not load data automatically.")
            print("Make sure the CSV files are in the current directory:")
            print("   • Respiratory System Condtions.csv")
            print("   • Respiratory System Treatment.csv .csv")
            print("\nYou can use 'reload' command to try loading again.")
        
        print("\nType 'help' for available commands or 'quit' to exit.")
        
        while True:
            try:
                command = input("\n🔍 Authi 1.0> ").strip()
                
                if not command:
                    continue
                
                parts = command.split()
                cmd = parts[0].lower()
                
                if cmd in ['quit', 'exit', 'q']:
                    print("👋 Goodbye!")
                    break
                
                elif cmd in ['help', 'h']:
                    self.show_help()
                
                elif cmd in ['list', 'ls']:
                    self.list_conditions()
                
                elif cmd == 'query':
                    if len(parts) < 2:
                        print("❌ Usage: query <condition_name>")
                        print("Example: query Asthma")
                    else:
                        condition_name = ' '.join(parts[1:])
                        self.query_condition(condition_name)
                
                elif cmd == 'summary':
                    if len(parts) < 2:
                        print("❌ Usage: summary <condition_name>")
                        print("Example: summary COPD")
                    else:
                        condition_name = ' '.join(parts[1:])
                        self.show_summary(condition_name)
                
                elif cmd == 'stats':
                    self.show_stats()
                
                elif cmd == 'export':
                    if len(parts) < 2:
                        print("❌ Usage: export <filename>")
                        print("Example: export my_data.json")
                    else:
                        filename = parts[1]
                        self.export_data(filename)
                
                elif cmd == 'reload':
                    self.reload_data()
                
                else:
                    print(f"❌ Unknown command: {cmd}")
                    print("Type 'help' for available commands.")
            
            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                break
            except EOFError:
                print("\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"❌ Error: {e}")


def main():
    """Main entry point"""
    cli = AuthiCLI()
    cli.run()


if __name__ == "__main__":
    main()

