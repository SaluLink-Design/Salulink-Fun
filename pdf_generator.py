#!/usr/bin/env python3
"""
PDF Generator Module for SaluLink App

This module generates PMB-compliant PDF documentation with clinical notes,
condition information, ICD-10 codes, treatments, and evidence.
"""

import os
from datetime import datetime
from typing import Dict, List, Any
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.colors import HexColor, black, white
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.lib import colors
import io
import base64

class PDFGenerator:
    """
    PDF generator for PMB-compliant documentation
    """
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Setup custom paragraph styles"""
        # Header style
        if 'CustomHeader' not in self.styles:
            self.styles.add(ParagraphStyle(
                name='CustomHeader',
                parent=self.styles['Heading1'],
                fontSize=18,
                spaceAfter=12,
                textColor=HexColor('#1C1C1C'),
                alignment=TA_CENTER
            ))
        
        # Section header style
        if 'SectionHeader' not in self.styles:
            self.styles.add(ParagraphStyle(
                name='SectionHeader',
                parent=self.styles['Heading2'],
                fontSize=14,
                spaceAfter=8,
                textColor=HexColor('#38B6FF'),
                borderWidth=1,
                borderColor=HexColor('#38B6FF'),
                borderPadding=5
            ))
        
        # Body text style
        if 'CustomBodyText' not in self.styles:
            self.styles.add(ParagraphStyle(
                name='CustomBodyText',
                parent=self.styles['Normal'],
                fontSize=11,
                spaceAfter=6,
                alignment=TA_JUSTIFY
            ))
        
        # Code style
        if 'CodeText' not in self.styles:
            self.styles.add(ParagraphStyle(
                name='CodeText',
                parent=self.styles['Normal'],
                fontSize=10,
                fontName='Courier',
                textColor=HexColor('#666666'),
                leftIndent=20
            ))
        
        # Treatment item style
        if 'TreatmentItem' not in self.styles:
            self.styles.add(ParagraphStyle(
                name='TreatmentItem',
                parent=self.styles['Normal'],
                fontSize=10,
                spaceAfter=4,
                leftIndent=20,
                bulletIndent=10
            ))
    
    def generate_pmb_documentation(self, data: Dict[str, Any]) -> str:
        """
        Generate PMB-compliant PDF documentation
        
        Args:
            data: Dictionary containing all documentation data
            
        Returns:
            Path to generated PDF file
        """
        # Create filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"saluLink_pmb_documentation_{timestamp}.pdf"
        filepath = os.path.join(os.getcwd(), filename)
        
        # Create PDF document
        doc = SimpleDocTemplate(
            filepath,
            pagesize=A4,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=18
        )
        
        # Build content
        story = []
        
        # Add header
        story.extend(self._create_header())
        story.append(Spacer(1, 20))
        
        # Add clinical note section
        story.extend(self._create_clinical_note_section(data['clinical_note']))
        story.append(Spacer(1, 20))
        
        # Add condition and ICD codes section
        story.extend(self._create_condition_section(data['condition'], data['icd_codes']))
        story.append(Spacer(1, 20))
        
        # Add treatment sections
        story.extend(self._create_treatment_sections(data['treatments']))
        story.append(Spacer(1, 20))
        
        # Add evidence section
        story.extend(self._create_evidence_section(data['evidence']))
        story.append(Spacer(1, 20))
        
        # Add footer
        story.extend(self._create_footer(data['timestamp']))
        
        # Build PDF
        doc.build(story)
        
        return filepath
    
    def _create_header(self) -> List:
        """Create PDF header"""
        elements = []
        
        # Main title
        elements.append(Paragraph("SaluLink Specialist Aid Documentation", self.styles['CustomHeader']))
        elements.append(Paragraph("Respiratory System Conditions - PMB Compliance", self.styles['Heading3']))
        elements.append(Spacer(1, 12))
        
        # Disclaimer
        disclaimer_text = """
        <b>DISCLAIMER:</b> This documentation is generated for PMB compliance purposes only. 
        This system does not submit requests to medical aids directly.
        """
        elements.append(Paragraph(disclaimer_text, self.styles['CustomBodyText']))
        
        return elements
    
    def _create_clinical_note_section(self, clinical_note: str) -> List:
        """Create clinical note section"""
        elements = []
        
        elements.append(Paragraph("CLINICAL NOTE", self.styles['SectionHeader']))
        elements.append(Spacer(1, 8))
        
        # Format clinical note
        formatted_note = clinical_note.replace('\n', '<br/>')
        elements.append(Paragraph(formatted_note, self.styles['CustomBodyText']))
        
        return elements
    
    def _create_condition_section(self, condition: str, icd_codes: List[Dict]) -> List:
        """Create condition and ICD codes section"""
        elements = []
        
        elements.append(Paragraph("CONDITION ANALYSIS", self.styles['SectionHeader']))
        elements.append(Spacer(1, 8))
        
        # Detected condition
        elements.append(Paragraph(f"<b>Detected Condition:</b> {condition}", self.styles['CustomBodyText']))
        elements.append(Spacer(1, 8))
        
        # ICD-10 codes table
        if icd_codes:
            elements.append(Paragraph("<b>Selected ICD-10 Codes:</b>", self.styles['CustomBodyText']))
            elements.append(Spacer(1, 4))
            
            # Create table data
            table_data = [['Code', 'Description']]
            for code_info in icd_codes:
                table_data.append([code_info['code'], code_info['description']])
            
            # Create table
            table = Table(table_data, colWidths=[1.5*inch, 4*inch])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), HexColor('#38B6FF')),
                ('TEXTCOLOR', (0, 0), (-1, 0), white),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), HexColor('#F7F9FB')),
                ('GRID', (0, 0), (-1, -1), 1, black)
            ]))
            
            elements.append(table)
        
        return elements
    
    def _create_treatment_sections(self, treatments: Dict[str, List]) -> List:
        """Create treatment sections"""
        elements = []
        
        # Diagnostic Basket
        if treatments['diagnostic']:
            elements.append(Paragraph("DIAGNOSTIC BASKET", self.styles['SectionHeader']))
            elements.append(Spacer(1, 8))
            
            for i, treatment in enumerate(treatments['diagnostic'], 1):
                treatment_text = f"""
                <b>{i}. {treatment['description']}</b><br/>
                Code: {treatment['code']}<br/>
                Coverage: {treatment['coverage_count']} procedure(s)
                """
                elements.append(Paragraph(treatment_text, self.styles['TreatmentItem']))
                elements.append(Spacer(1, 4))
        
        # Ongoing Management Basket
        if treatments['ongoing']:
            elements.append(Paragraph("ONGOING MANAGEMENT BASKET", self.styles['SectionHeader']))
            elements.append(Spacer(1, 8))
            
            for i, treatment in enumerate(treatments['ongoing'], 1):
                specialist_info = ""
                if treatment.get('specialist_coverage'):
                    specialist_info = f"<br/>Specialist Coverage: {treatment['specialist_coverage']} per year"
                
                treatment_text = f"""
                <b>{i}. {treatment['description']}</b><br/>
                Code: {treatment['code']}<br/>
                Coverage: {treatment['coverage_count']} procedure(s){specialist_info}
                """
                elements.append(Paragraph(treatment_text, self.styles['TreatmentItem']))
                elements.append(Spacer(1, 4))
        
        return elements
    
    def _create_evidence_section(self, evidence: Dict[str, List]) -> List:
        """Create evidence section"""
        elements = []
        
        if evidence:
            elements.append(Paragraph("SUPPORTING EVIDENCE", self.styles['SectionHeader']))
            elements.append(Spacer(1, 8))
            
            for treatment_code, files in evidence.items():
                elements.append(Paragraph(f"<b>Treatment Code: {treatment_code}</b>", self.styles['BodyText']))
                elements.append(Spacer(1, 4))
                
                for file in files:
                    file_info = f"• {file.name} ({self._format_file_size(file.size)})"
                    elements.append(Paragraph(file_info, self.styles['CodeText']))
                
                elements.append(Spacer(1, 8))
        else:
            elements.append(Paragraph("SUPPORTING EVIDENCE", self.styles['SectionHeader']))
            elements.append(Spacer(1, 8))
            elements.append(Paragraph("No evidence files uploaded.", self.styles['CustomBodyText']))
        
        return elements
    
    def _create_footer(self, timestamp: str) -> List:
        """Create PDF footer"""
        elements = []
        
        elements.append(Spacer(1, 20))
        elements.append(Paragraph("_" * 50, self.styles['Normal']))
        elements.append(Spacer(1, 8))
        
        footer_text = f"""
        Generated by SaluLink Specialist Aid Documentation App<br/>
        Generated on: {timestamp}<br/>
        This document is for PMB compliance documentation purposes only.
        """
        elements.append(Paragraph(footer_text, self.styles['CodeText']))
        
        return elements
    
    def _format_file_size(self, size_bytes: int) -> str:
        """Format file size in human readable format"""
        if size_bytes < 1024:
            return f"{size_bytes} B"
        elif size_bytes < 1024 * 1024:
            return f"{size_bytes / 1024:.1f} KB"
        else:
            return f"{size_bytes / (1024 * 1024):.1f} MB"
    
    def create_summary_report(self, data: Dict[str, Any]) -> str:
        """
        Create a summary report for the documentation
        
        Args:
            data: Documentation data
            
        Returns:
            Summary text
        """
        summary = f"""
        PMB Documentation Summary
        ========================
        
        Condition: {data['condition']}
        ICD-10 Codes: {len(data['icd_codes'])} selected
        Diagnostic Procedures: {len(data['treatments']['diagnostic'])}
        Ongoing Management Procedures: {len(data['treatments']['ongoing'])}
        Evidence Files: {sum(len(files) for files in data['evidence'].values())}
        
        Generated: {data['timestamp']}
        """
        
        return summary

# Example usage
def test_pdf_generator():
    """Test the PDF generator with sample data"""
    generator = PDFGenerator()
    
    sample_data = {
        'clinical_note': "Patient presents with acute asthma exacerbation. History of wheezing and shortness of breath. Using albuterol inhaler.",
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
    
    try:
        pdf_path = generator.generate_pmb_documentation(sample_data)
        print(f"PDF generated successfully: {pdf_path}")
        
        summary = generator.create_summary_report(sample_data)
        print("\nSummary:")
        print(summary)
        
    except Exception as e:
        print(f"Error generating PDF: {str(e)}")

if __name__ == "__main__":
    test_pdf_generator()
