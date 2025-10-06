#!/usr/bin/env python3
"""
ClinicalBERT Integration Module for SaluLink App

This module integrates ClinicalBERT for respiratory condition detection
from clinical notes. It focuses on detecting Asthma, Bronchiectasis, and COPD.
"""

import torch
import re
from typing import Optional, Dict, List
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ClinicalBERTModel:
    """
    ClinicalBERT model wrapper for respiratory condition detection
    """
    
    def __init__(self):
        self.model = None
        self.tokenizer = None
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.condition_keywords = self._initialize_condition_keywords()
        
    def _initialize_condition_keywords(self) -> Dict[str, List[str]]:
        """Initialize keywords for each respiratory condition"""
        return {
            'Asthma': [
                'asthma', 'asthmatic', 'bronchospasm', 'wheezing', 'wheeze',
                'shortness of breath', 'dyspnea', 'respiratory distress',
                'bronchial hyperreactivity', 'airway obstruction', 'peak flow',
                'inhaler', 'bronchodilator', 'albuterol', 'salbutamol',
                'asthma attack', 'asthma exacerbation', 'status asthmaticus'
            ],
            'Bronchiectasis': [
                'bronchiectasis', 'bronchiectatic', 'dilated airways',
                'chronic cough', 'purulent sputum', 'recurrent infections',
                'lung abscess', 'hemoptysis', 'chest ct', 'bronchography',
                'cystic fibrosis', 'post-infectious', 'congenital',
                'mucopurulent', 'bronchial dilation'
            ],
            'Chronic Obstructive Pulmonary Disease': [
                'copd', 'chronic obstructive pulmonary disease', 'emphysema',
                'chronic bronchitis', 'smoking history', 'pack years',
                'fev1', 'fvc', 'spirometry', 'lung function', 'airflow limitation',
                'hyperinflation', 'bullae', 'alpha-1 antitrypsin',
                'respiratory failure', 'oxygen therapy', 'pulmonary rehabilitation'
            ]
        }
    
    def detect_condition(self, clinical_note: str) -> Optional[str]:
        """
        Detect respiratory condition from clinical note
        
        Args:
            clinical_note: The clinical note text to analyze
            
        Returns:
            Detected condition name or None if no condition found
        """
        try:
            # Clean and normalize the text
            cleaned_note = self._clean_text(clinical_note)
            
            # First try keyword-based detection
            keyword_result = self._keyword_detection(cleaned_note)
            if keyword_result:
                logger.info(f"Condition detected via keywords: {keyword_result}")
                return keyword_result
            
            # If available, use ClinicalBERT model for more sophisticated detection
            if self.model is not None:
                bert_result = self._bert_detection(cleaned_note)
                if bert_result:
                    logger.info(f"Condition detected via ClinicalBERT: {bert_result}")
                    return bert_result
            
            # Fallback to pattern matching
            pattern_result = self._pattern_detection(cleaned_note)
            if pattern_result:
                logger.info(f"Condition detected via pattern matching: {pattern_result}")
                return pattern_result
            
            logger.info("No respiratory condition detected")
            return None
            
        except Exception as e:
            logger.error(f"Error in condition detection: {str(e)}")
            return None
    
    def _clean_text(self, text: str) -> str:
        """Clean and normalize text for analysis"""
        # Convert to lowercase
        text = text.lower()
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters but keep medical abbreviations
        text = re.sub(r'[^\w\s\.\-\(\)]', ' ', text)
        
        return text.strip()
    
    def _keyword_detection(self, text: str) -> Optional[str]:
        """Detect condition using keyword matching"""
        condition_scores = {}
        
        for condition, keywords in self.condition_keywords.items():
            score = 0
            matched_keywords = []
            
            for keyword in keywords:
                # Count occurrences of keyword
                count = text.count(keyword.lower())
                if count > 0:
                    score += count
                    matched_keywords.append(keyword)
            
            if score > 0:
                condition_scores[condition] = {
                    'score': score,
                    'matched_keywords': matched_keywords
                }
        
        if condition_scores:
            # Return condition with highest score
            best_condition = max(condition_scores.items(), key=lambda x: x[1]['score'])
            return best_condition[0]
        
        return None
    
    def _pattern_detection(self, text: str) -> Optional[str]:
        """Detect condition using regex patterns"""
        patterns = {
            'Asthma': [
                r'\basthma\b',
                r'\basthmatic\b',
                r'\bbronchospasm\b',
                r'\bwheez(ing|e)\b',
                r'\bstatus asthmaticus\b'
            ],
            'Bronchiectasis': [
                r'\bbronchiectasis\b',
                r'\bbronchiectatic\b',
                r'\bdilated airways\b',
                r'\bpurulent sputum\b'
            ],
            'Chronic Obstructive Pulmonary Disease': [
                r'\bcopd\b',
                r'\bchronic obstructive pulmonary disease\b',
                r'\bemphysema\b',
                r'\bchronic bronchitis\b'
            ]
        }
        
        condition_scores = {}
        
        for condition, pattern_list in patterns.items():
            score = 0
            for pattern in pattern_list:
                matches = re.findall(pattern, text, re.IGNORECASE)
                score += len(matches)
            
            if score > 0:
                condition_scores[condition] = score
        
        if condition_scores:
            best_condition = max(condition_scores.items(), key=lambda x: x[1])
            return best_condition[0]
        
        return None
    
    def _bert_detection(self, text: str) -> Optional[str]:
        """
        Detect condition using ClinicalBERT model
        This is a placeholder for actual ClinicalBERT integration
        """
        # TODO: Implement actual ClinicalBERT model loading and inference
        # For now, return None to use keyword-based detection
        return None
    
    def get_condition_confidence(self, clinical_note: str, detected_condition: str) -> float:
        """
        Get confidence score for detected condition
        
        Args:
            clinical_note: The clinical note text
            detected_condition: The detected condition name
            
        Returns:
            Confidence score between 0 and 1
        """
        try:
            cleaned_note = self._clean_text(clinical_note)
            
            if detected_condition not in self.condition_keywords:
                return 0.0
            
            keywords = self.condition_keywords[detected_condition]
            total_matches = 0
            
            for keyword in keywords:
                total_matches += cleaned_note.count(keyword.lower())
            
            # Calculate confidence based on keyword matches
            # More matches = higher confidence
            max_possible_matches = len(keywords) * 3  # Assume max 3 occurrences per keyword
            confidence = min(total_matches / max_possible_matches, 1.0)
            
            return confidence
            
        except Exception as e:
            logger.error(f"Error calculating confidence: {str(e)}")
            return 0.0
    
    def get_detection_details(self, clinical_note: str) -> Dict:
        """
        Get detailed analysis of the clinical note
        
        Args:
            clinical_note: The clinical note text
            
        Returns:
            Dictionary with detailed analysis results
        """
        cleaned_note = self._clean_text(clinical_note)
        
        details = {
            'original_note': clinical_note,
            'cleaned_note': cleaned_note,
            'condition_scores': {},
            'matched_keywords': {},
            'confidence_scores': {}
        }
        
        # Calculate scores for all conditions
        for condition, keywords in self.condition_keywords.items():
            score = 0
            matched = []
            
            for keyword in keywords:
                count = cleaned_note.count(keyword.lower())
                if count > 0:
                    score += count
                    matched.append(keyword)
            
            details['condition_scores'][condition] = score
            details['matched_keywords'][condition] = matched
            
            # Calculate confidence
            max_possible = len(keywords) * 3
            confidence = min(score / max_possible, 1.0) if max_possible > 0 else 0.0
            details['confidence_scores'][condition] = confidence
        
        return details

# Example usage and testing
def test_clinical_bert():
    """Test the ClinicalBERT model with sample notes"""
    model = ClinicalBERTModel()
    
    test_notes = [
        "Patient presents with acute asthma exacerbation. History of wheezing and shortness of breath. Using albuterol inhaler.",
        "Chronic cough with purulent sputum. CT shows bronchiectasis with dilated airways.",
        "65-year-old smoker with COPD. FEV1/FVC ratio shows airflow limitation. Emphysema on imaging.",
        "Patient has no respiratory symptoms. Normal lung examination."
    ]
    
    print("Testing ClinicalBERT Model:")
    print("=" * 50)
    
    for i, note in enumerate(test_notes, 1):
        print(f"\nTest Case {i}:")
        print(f"Note: {note}")
        
        detected = model.detect_condition(note)
        print(f"Detected Condition: {detected}")
        
        if detected:
            confidence = model.get_condition_confidence(note, detected)
            print(f"Confidence: {confidence:.2f}")
        
        details = model.get_detection_details(note)
        print(f"All Condition Scores: {details['condition_scores']}")

if __name__ == "__main__":
    test_clinical_bert()
