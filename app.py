#!/usr/bin/env python3
"""
SaluLink Specialist Aid Documentation App
Respiratory System Conditions - PMB Compliance Tool

This Streamlit application assists specialists in documenting respiratory cases
for Prescribed Minimum Benefit (PMB) compliance by integrating:
- ClinicalBERT for condition detection
- Authi 1.0 for treatment mapping
- Evidence upload and PDF export functionality
"""

import streamlit as st
import pandas as pd
import json
import os
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import base64
from datetime import datetime

# Import our custom modules
from authi_model import AuthiModel
from clinical_bert import ClinicalBERTModel
from pdf_generator import PDFGenerator

# Page configuration
st.set_page_config(
    page_title="SaluLink Specialist Aid Documentation App",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1C1C1C;
        text-align: center;
        margin-bottom: 2rem;
    }
    
    .section-header {
        font-size: 1.5rem;
        font-weight: 600;
        color: #1C1C1C;
        margin-top: 2rem;
        margin-bottom: 1rem;
        border-bottom: 2px solid #38B6FF;
        padding-bottom: 0.5rem;
    }
    
    .condition-card {
        background-color: #F7F9FB;
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid #38B6FF;
        margin: 1rem 0;
    }
    
    .treatment-card {
        background-color: #FFFFFF;
        padding: 1rem;
        border-radius: 8px;
        border: 1px solid #E5E7EB;
        margin: 0.5rem 0;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
    }
    
    .success-message {
        background-color: #D1FAE5;
        color: #065F46;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #10B981;
    }
    
    .warning-message {
        background-color: #FEF3C7;
        color: #92400E;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #F59E0B;
    }
    
    .error-message {
        background-color: #FEE2E2;
        color: #991B1B;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #EF4444;
    }
    
    .sidebar .sidebar-content {
        background: linear-gradient(180deg, rgba(178, 176, 176, 1) 0%, rgba(76, 75, 75, 1) 100%);
    }
    
    .stButton > button {
        background-color: #1C1C1C;
        color: white;
        border-radius: 8px;
        border: none;
        padding: 0.5rem 1rem;
        font-weight: 500;
    }
    
    .stButton > button:hover {
        background-color: #374151;
        color: white;
    }
</style>
""", unsafe_allow_html=True)

class SaluLinkApp:
    """Main application class for SaluLink Specialist Aid Documentation App"""
    
    def __init__(self):
        self.authi_model = None
        self.clinical_bert = None
        self.pdf_generator = None
        self.session_state = st.session_state
        
        # Initialize session state
        if 'current_step' not in self.session_state:
            self.session_state.current_step = 1
        if 'clinical_note' not in self.session_state:
            self.session_state.clinical_note = ""
        if 'detected_condition' not in self.session_state:
            self.session_state.detected_condition = None
        if 'selected_icd_codes' not in self.session_state:
            self.session_state.selected_icd_codes = []
        if 'selected_treatments' not in self.session_state:
            self.session_state.selected_treatments = {'diagnostic': [], 'ongoing': []}
        if 'uploaded_evidence' not in self.session_state:
            self.session_state.uploaded_evidence = {}
        if 'analysis_complete' not in self.session_state:
            self.session_state.analysis_complete = False
    
    def initialize_models(self):
        """Initialize the Authi and ClinicalBERT models"""
        try:
            # Initialize Authi model
            if self.authi_model is None:
                self.authi_model = AuthiModel()
                self.authi_model.load_data(
                    "Respiratory System Condtions.csv",
                    "Respiratory System Treatment.csv .csv"
                )
            
            # Initialize ClinicalBERT model
            if self.clinical_bert is None:
                self.clinical_bert = ClinicalBERTModel()
            
            # Initialize PDF generator
            if self.pdf_generator is None:
                self.pdf_generator = PDFGenerator()
                
            return True
        except Exception as e:
            st.error(f"Error initializing models: {str(e)}")
            return False
    
    def render_sidebar(self):
        """Render the sidebar navigation"""
        st.sidebar.markdown("## 🏥 SaluLink")
        st.sidebar.markdown("### Specialist Aid Documentation")
        
        # Navigation
        st.sidebar.markdown("---")
        st.sidebar.markdown("### Navigation")
        
        steps = [
            ("📝 Clinical Note Analysis", 1),
            ("🔍 Condition Confirmation", 2),
            ("💊 Treatment Mapping", 3),
            ("📎 Evidence Upload", 4),
            ("📄 Export Documentation", 5)
        ]
        
        for step_name, step_num in steps:
            if st.sidebar.button(step_name, key=f"nav_{step_num}"):
                self.session_state.current_step = step_num
        
        # Current step indicator
        st.sidebar.markdown("---")
        st.sidebar.markdown(f"**Current Step:** {self.session_state.current_step}/5")
        
        # Progress bar
        progress = self.session_state.current_step / 5
        st.sidebar.progress(progress)
        
        # Sidebar actions
        st.sidebar.markdown("---")
        st.sidebar.markdown("### Actions")
        
        if st.sidebar.button("🔄 New Analysis"):
            self.reset_session()
        
        if st.sidebar.button("💾 Save Session"):
            self.save_session()
        
        if st.sidebar.button("📂 Load Session"):
            self.load_session()
        
        # Disclaimer
        st.sidebar.markdown("---")
        st.sidebar.markdown("### ⚠️ Disclaimer")
        st.sidebar.markdown("""
        This app does not submit requests to medical aids. 
        It assists in documentation for PMB compliance only.
        """)
    
    def reset_session(self):
        """Reset the current session"""
        for key in ['clinical_note', 'detected_condition', 'selected_icd_codes', 
                   'selected_treatments', 'uploaded_evidence', 'analysis_complete']:
            if key in self.session_state:
                del self.session_state[key]
        self.session_state.current_step = 1
        st.rerun()
    
    def save_session(self):
        """Save current session to file"""
        session_data = {
            'clinical_note': self.session_state.clinical_note,
            'detected_condition': self.session_state.detected_condition,
            'selected_icd_codes': self.session_state.selected_icd_codes,
            'selected_treatments': self.session_state.selected_treatments,
            'uploaded_evidence': self.session_state.uploaded_evidence,
            'timestamp': datetime.now().isoformat()
        }
        
        with open('session_backup.json', 'w') as f:
            json.dump(session_data, f, indent=2)
        
        st.success("Session saved successfully!")
    
    def load_session(self):
        """Load session from file"""
        try:
            with open('session_backup.json', 'r') as f:
                session_data = json.load(f)
            
            self.session_state.clinical_note = session_data.get('clinical_note', '')
            self.session_state.detected_condition = session_data.get('detected_condition')
            self.session_state.selected_icd_codes = session_data.get('selected_icd_codes', [])
            self.session_state.selected_treatments = session_data.get('selected_treatments', {'diagnostic': [], 'ongoing': []})
            self.session_state.uploaded_evidence = session_data.get('uploaded_evidence', {})
            
            st.success("Session loaded successfully!")
            st.rerun()
        except FileNotFoundError:
            st.error("No saved session found.")
        except Exception as e:
            st.error(f"Error loading session: {str(e)}")
    
    def render_step_1(self):
        """Render Step 1: Clinical Note Analysis"""
        st.markdown('<div class="section-header">📝 Clinical Note Analysis</div>', unsafe_allow_html=True)
        
        st.markdown("""
        Paste or type the clinical note below. The system will analyze it using ClinicalBERT 
        to detect respiratory conditions (Asthma, Bronchiectasis, or COPD).
        """)
        
        # Text input for clinical note
        clinical_note = st.text_area(
            "Patient Notes:",
            value=self.session_state.clinical_note,
            height=200,
            placeholder="Enter the clinical note here...",
            help="Paste the complete clinical note for analysis"
        )
        
        self.session_state.clinical_note = clinical_note
        
        # Analysis button
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("🔍 Analyse Note", type="primary", use_container_width=True):
                if clinical_note.strip():
                    self.analyze_clinical_note(clinical_note)
                else:
                    st.warning("Please enter a clinical note before analysis.")
    
    def analyze_clinical_note(self, note: str):
        """Analyze clinical note using ClinicalBERT"""
        with st.spinner("Analyzing clinical note..."):
            try:
                # Use ClinicalBERT to detect condition
                detected_condition = self.clinical_bert.detect_condition(note)
                
                if detected_condition:
                    self.session_state.detected_condition = detected_condition
                    self.session_state.analysis_complete = True
                    
                    st.success(f"✅ Condition detected: **{detected_condition}**")
                    
                    # Show next step button
                    st.markdown("---")
                    col1, col2, col3 = st.columns([1, 2, 1])
                    with col2:
                        if st.button("➡️ Continue to Condition Confirmation", type="primary", use_container_width=True):
                            self.session_state.current_step = 2
                            st.rerun()
                else:
                    st.warning("⚠️ No respiratory condition detected. Please check the note or try a different note.")
                    
            except Exception as e:
                st.error(f"Error during analysis: {str(e)}")
    
    def render_step_2(self):
        """Render Step 2: Condition Confirmation"""
        st.markdown('<div class="section-header">🔍 Condition Confirmation</div>', unsafe_allow_html=True)
        
        if not self.session_state.detected_condition:
            st.error("No condition detected. Please go back to Step 1.")
            return
        
        detected_condition = self.session_state.detected_condition
        
        # Get condition data from Authi
        condition_data = self.authi_model.query_condition(detected_condition)
        
        if not condition_data:
            st.error(f"Condition '{detected_condition}' not found in database.")
            return
        
        # Display detected condition
        st.markdown(f"""
        <div class="condition-card">
            <h3>Detected Condition: {condition_data['name']}</h3>
            <p>Please review and confirm the ICD-10 codes below:</p>
        </div>
        """, unsafe_allow_html=True)
        
        # ICD-10 codes selection
        st.markdown("### ICD-10 Codes and Descriptions")
        
        selected_codes = []
        for i, (code, desc) in enumerate(zip(condition_data['icd_codes'], condition_data['descriptions'])):
            col1, col2 = st.columns([1, 4])
            
            with col1:
                is_selected = st.checkbox(f"Select", key=f"icd_{i}")
            
            with col2:
                st.markdown(f"**{code}**: {desc}")
            
            if is_selected:
                selected_codes.append({
                    'code': code,
                    'description': desc
                })
        
        self.session_state.selected_icd_codes = selected_codes
        
        # Show selected codes summary
        if selected_codes:
            st.markdown("### Selected ICD-10 Codes:")
            for code_info in selected_codes:
                st.markdown(f"• **{code_info['code']}**: {code_info['description']}")
        
        # Navigation buttons
        st.markdown("---")
        col1, col2, col3 = st.columns([1, 1, 1])
        
        with col1:
            if st.button("⬅️ Back to Analysis"):
                self.session_state.current_step = 1
                st.rerun()
        
        with col3:
            if st.button("➡️ Continue to Treatment Mapping", type="primary"):
                if selected_codes:
                    self.session_state.current_step = 3
                    st.rerun()
                else:
                    st.warning("Please select at least one ICD-10 code.")
    
    def render_step_3(self):
        """Render Step 3: Treatment Mapping"""
        st.markdown('<div class="section-header">💊 Treatment Mapping</div>', unsafe_allow_html=True)
        
        if not self.session_state.detected_condition or not self.session_state.selected_icd_codes:
            st.error("Please complete previous steps first.")
            return
        
        condition_data = self.authi_model.query_condition(self.session_state.detected_condition)
        
        # Diagnostic Basket
        st.markdown("### 🔬 Diagnostic Basket")
        diagnostic_procedures = condition_data['diagnostic_basket']['procedures']
        
        selected_diagnostic = []
        for i, proc in enumerate(diagnostic_procedures):
            col1, col2, col3 = st.columns([1, 3, 1])
            
            with col1:
                is_selected = st.checkbox("Select", key=f"diag_{i}")
            
            with col2:
                st.markdown(f"""
                <div class="treatment-card">
                    <strong>{proc['description']}</strong><br>
                    Code: {proc['code']}<br>
                    Coverage: {proc['coverage_count']} procedure(s)
                </div>
                """, unsafe_allow_html=True)
            
            with col3:
                st.markdown(f"**{proc['coverage_count']}**")
            
            if is_selected:
                selected_diagnostic.append(proc)
        
        # Ongoing Management Basket
        st.markdown("### 🏥 Ongoing Management Basket")
        ongoing_procedures = condition_data['ongoing_management_basket']['procedures']
        
        selected_ongoing = []
        for i, proc in enumerate(ongoing_procedures):
            col1, col2, col3 = st.columns([1, 3, 1])
            
            with col1:
                is_selected = st.checkbox("Select", key=f"ongoing_{i}")
            
            with col2:
                specialist_info = f"<br>Specialist Coverage: {proc['specialist_coverage']} per year" if proc.get('specialist_coverage') else ""
                st.markdown(f"""
                <div class="treatment-card">
                    <strong>{proc['description']}</strong><br>
                    Code: {proc['code']}<br>
                    Coverage: {proc['coverage_count']} procedure(s){specialist_info}
                </div>
                """, unsafe_allow_html=True)
            
            with col3:
                st.markdown(f"**{proc['coverage_count']}**")
            
            if is_selected:
                selected_ongoing.append(proc)
        
        # Update session state
        self.session_state.selected_treatments = {
            'diagnostic': selected_diagnostic,
            'ongoing': selected_ongoing
        }
        
        # Summary
        if selected_diagnostic or selected_ongoing:
            st.markdown("### 📋 Selected Treatments Summary")
            
            if selected_diagnostic:
                st.markdown("**Diagnostic Procedures:**")
                for proc in selected_diagnostic:
                    st.markdown(f"• {proc['description']} ({proc['code']})")
            
            if selected_ongoing:
                st.markdown("**Ongoing Management Procedures:**")
                for proc in selected_ongoing:
                    st.markdown(f"• {proc['description']} ({proc['code']})")
        
        # Navigation buttons
        st.markdown("---")
        col1, col2, col3 = st.columns([1, 1, 1])
        
        with col1:
            if st.button("⬅️ Back to Confirmation"):
                self.session_state.current_step = 2
                st.rerun()
        
        with col3:
            if st.button("➡️ Continue to Evidence Upload", type="primary"):
                if selected_diagnostic or selected_ongoing:
                    self.session_state.current_step = 4
                    st.rerun()
                else:
                    st.warning("Please select at least one treatment.")
    
    def render_step_4(self):
        """Render Step 4: Evidence Upload"""
        st.markdown('<div class="section-header">📎 Evidence Upload</div>', unsafe_allow_html=True)
        
        if not self.session_state.selected_treatments['diagnostic'] and not self.session_state.selected_treatments['ongoing']:
            st.error("Please complete treatment selection first.")
            return
        
        st.markdown("""
        Upload supporting documentation for each selected treatment. This evidence will be 
        included in the final PMB-compliant documentation.
        """)
        
        all_treatments = self.session_state.selected_treatments['diagnostic'] + self.session_state.selected_treatments['ongoing']
        
        for i, treatment in enumerate(all_treatments):
            st.markdown(f"### {treatment['description']} ({treatment['code']})")
            
            uploaded_files = st.file_uploader(
                f"Upload evidence for {treatment['description']}",
                type=['pdf', 'png', 'jpg', 'jpeg', 'doc', 'docx'],
                accept_multiple_files=True,
                key=f"evidence_{i}"
            )
            
            if uploaded_files:
                self.session_state.uploaded_evidence[treatment['code']] = uploaded_files
                
                # Display uploaded files
                for file in uploaded_files:
                    st.markdown(f"✅ **{file.name}** ({file.size} bytes)")
        
        # Navigation buttons
        st.markdown("---")
        col1, col2, col3 = st.columns([1, 1, 1])
        
        with col1:
            if st.button("⬅️ Back to Treatment Mapping"):
                self.session_state.current_step = 3
                st.rerun()
        
        with col3:
            if st.button("➡️ Generate Documentation", type="primary"):
                self.session_state.current_step = 5
                st.rerun()
    
    def render_step_5(self):
        """Render Step 5: Export Documentation"""
        st.markdown('<div class="section-header">📄 Export Documentation</div>', unsafe_allow_html=True)
        
        # Summary of all selections
        st.markdown("### 📋 Documentation Summary")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Clinical Note:**")
            st.text_area("", value=self.session_state.clinical_note, height=100, disabled=True)
            
            st.markdown("**Detected Condition:**")
            st.info(self.session_state.detected_condition)
            
            st.markdown("**Selected ICD-10 Codes:**")
            for code_info in self.session_state.selected_icd_codes:
                st.markdown(f"• {code_info['code']}: {code_info['description']}")
        
        with col2:
            st.markdown("**Selected Treatments:**")
            
            if self.session_state.selected_treatments['diagnostic']:
                st.markdown("**Diagnostic:**")
                for proc in self.session_state.selected_treatments['diagnostic']:
                    st.markdown(f"• {proc['description']} ({proc['code']})")
            
            if self.session_state.selected_treatments['ongoing']:
                st.markdown("**Ongoing Management:**")
                for proc in self.session_state.selected_treatments['ongoing']:
                    st.markdown(f"• {proc['description']} ({proc['code']})")
            
            st.markdown("**Uploaded Evidence:**")
            evidence_count = sum(len(files) for files in self.session_state.uploaded_evidence.values())
            st.info(f"{evidence_count} files uploaded")
        
        # Generate PDF button
        st.markdown("---")
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col2:
            if st.button("📄 Generate PMB-Compliant PDF", type="primary", use_container_width=True):
                self.generate_pdf()
        
        # Navigation buttons
        st.markdown("---")
        col1, col2, col3 = st.columns([1, 1, 1])
        
        with col1:
            if st.button("⬅️ Back to Evidence Upload"):
                self.session_state.current_step = 4
                st.rerun()
        
        with col3:
            if st.button("🔄 New Analysis"):
                self.reset_session()
    
    def generate_pdf(self):
        """Generate the final PDF documentation"""
        with st.spinner("Generating PMB-compliant documentation..."):
            try:
                # Prepare data for PDF generation
                pdf_data = {
                    'clinical_note': self.session_state.clinical_note,
                    'condition': self.session_state.detected_condition,
                    'icd_codes': self.session_state.selected_icd_codes,
                    'treatments': self.session_state.selected_treatments,
                    'evidence': self.session_state.uploaded_evidence,
                    'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
                
                # Generate PDF
                pdf_path = self.pdf_generator.generate_pmb_documentation(pdf_data)
                
                # Provide download link
                with open(pdf_path, "rb") as pdf_file:
                    pdf_bytes = pdf_file.read()
                
                st.success("✅ PMB-compliant documentation generated successfully!")
                
                st.download_button(
                    label="📥 Download PDF Documentation",
                    data=pdf_bytes,
                    file_name=f"saluLink_pmb_documentation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                    mime="application/pdf"
                )
                
            except Exception as e:
                st.error(f"Error generating PDF: {str(e)}")
    
    def run(self):
        """Main application runner"""
        # Initialize models
        if not self.initialize_models():
            st.error("Failed to initialize models. Please check the configuration.")
            return
        
        # Render sidebar
        self.render_sidebar()
        
        # Main content area
        st.markdown('<div class="main-header">🏥 SaluLink Specialist Aid Documentation App</div>', unsafe_allow_html=True)
        st.markdown('<div style="text-align: center; color: #666; margin-bottom: 2rem;">Respiratory System Conditions - PMB Compliance Tool</div>', unsafe_allow_html=True)
        
        # Render current step
        if self.session_state.current_step == 1:
            self.render_step_1()
        elif self.session_state.current_step == 2:
            self.render_step_2()
        elif self.session_state.current_step == 3:
            self.render_step_3()
        elif self.session_state.current_step == 4:
            self.render_step_4()
        elif self.session_state.current_step == 5:
            self.render_step_5()

def main():
    """Main function"""
    app = SaluLinkApp()
    app.run()

if __name__ == "__main__":
    main()
