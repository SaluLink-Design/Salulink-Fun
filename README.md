# SaluLink Specialist Aid Documentation App

A comprehensive Streamlit application that assists specialists and assistant teams in documenting respiratory cases for Prescribed Minimum Benefit (PMB) compliance. The app integrates clinical note analysis, condition detection, ICD-10 mapping, and treatment basket matching.

## 🏥 Overview

The SaluLink app provides a complete workflow for PMB-compliant documentation:

1. **Clinical Note Analysis** - Uses ClinicalBERT to detect respiratory conditions
2. **Condition Confirmation** - Maps detected conditions to ICD-10 codes using Authi 1.0
3. **Treatment Mapping** - Links conditions to diagnostic and ongoing management baskets
4. **Evidence Upload** - Supports file uploads for supporting documentation
5. **PDF Export** - Generates standardized PMB-compliant documentation

## 🚀 Features

- **ClinicalBERT Integration**: Advanced NLP for condition detection from clinical notes
- **Authi 1.0 Engine**: Comprehensive condition-to-treatment mapping system
- **ICD-10 Code Matching**: Automatic mapping of conditions to relevant ICD-10 codes
- **Treatment Baskets**: Diagnostic and ongoing management procedure mapping
- **Evidence Management**: File upload and organization for supporting documentation
- **PDF Generation**: Professional PMB-compliant documentation export
- **Modern UI**: Clean, intuitive interface matching the Figma design
- **Session Management**: Save and load analysis sessions

## 📋 Supported Conditions

The app currently supports three respiratory conditions:

- **Asthma** (J45.0, J45.1, J45.8, J45.9, J46)
- **Bronchiectasis** (J47, Q33.4)
- **Chronic Obstructive Pulmonary Disease (COPD)** (J43.0-J43.9, J44.0-J44.9)

## 🛠️ Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Setup

1. **Clone or download the project files**

   ```bash
   # Ensure all files are in the same directory
   ls -la
   # Should include: app.py, authi_model.py, clinical_bert.py, pdf_generator.py, requirements.txt
   ```

2. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

3. **Verify CSV data files are present**

   ```bash
   ls *.csv
   # Should show: Respiratory System Condtions.csv, Respiratory System Treatment.csv .csv
   ```

## 🎯 Usage

### Starting the Application

```bash
streamlit run app.py
```

The app will open in your default web browser at `http://localhost:8501`

### Workflow

1. **Step 1: Clinical Note Analysis**
   - Paste or type the clinical note in the text area
   - Click "Analyse Note" to detect respiratory conditions
   - The system will identify Asthma, Bronchiectasis, or COPD

2. **Step 2: Condition Confirmation**
   - Review the detected condition
   - Select relevant ICD-10 codes from the provided list
   - Confirm your selections

3. **Step 3: Treatment Mapping**
   - Choose diagnostic procedures from the diagnostic basket
   - Select ongoing management procedures from the ongoing management basket
   - Review coverage limits and specialist requirements

4. **Step 4: Evidence Upload**
   - Upload supporting files for each selected treatment
   - Supported formats: PDF, PNG, JPG, JPEG, DOC, DOCX
   - Multiple files can be uploaded per treatment

5. **Step 5: Export Documentation**
   - Review the complete documentation summary
   - Generate and download the PMB-compliant PDF
   - The PDF includes all clinical notes, conditions, treatments, and evidence

### Navigation

- Use the sidebar to navigate between steps
- Progress is automatically saved in session state
- Use "New Analysis" to start over
- "Save Session" and "Load Session" for persistence

## 📁 Project Structure

```
SaluLink App/
├── app.py                          # Main Streamlit application
├── authi_model.py                  # Authi 1.0 treatment mapping engine
├── clinical_bert.py                # ClinicalBERT condition detection
├── pdf_generator.py                # PDF documentation generator
├── requirements.txt                 # Python dependencies
├── Respiratory System Condtions.csv # Condition and ICD-10 data
├── Respiratory System Treatment.csv .csv # Treatment basket data
├── authi_export.json              # Exported Authi data
├── demo_export.json               # Demo export data
└── README.md                       # This file
```

## 🔧 Technical Details

### Core Components

- **SaluLinkApp**: Main application class managing the workflow
- **AuthiModel**: Handles condition-to-treatment mapping and ICD-10 code matching
- **ClinicalBERTModel**: Performs NLP-based condition detection
- **PDFGenerator**: Creates professional PMB-compliant documentation

### Data Flow

1. Clinical note → ClinicalBERT → Condition detection
2. Condition → Authi 1.0 → ICD-10 codes and treatment baskets
3. User selections → Treatment mapping and evidence upload
4. All data → PDF generator → PMB-compliant documentation

### Dependencies

- **streamlit**: Web application framework
- **torch**: PyTorch for machine learning models
- **transformers**: Hugging Face transformers library
- **pandas**: Data manipulation and analysis
- **reportlab**: PDF generation
- **matplotlib/seaborn**: Data visualization (for attention analysis)

## 🎨 UI Design

The application follows the Figma design specifications:

- **Color Scheme**: Professional medical theme with blue accents (#38B6FF)
- **Layout**: Sidebar navigation with main content area
- **Typography**: Clean, readable fonts (Inter, Instrument Sans)
- **Components**: Card-based design with proper spacing and shadows
- **Responsive**: Works on desktop and tablet devices

## ⚠️ Important Notes

### Disclaimer

- This app **does not submit requests to medical aids**
- It assists in documentation for PMB compliance only
- All generated documentation should be reviewed by qualified medical professionals

### Data Privacy

- Clinical notes are processed locally
- No data is sent to external servers
- Session data can be saved locally for continuity

### Limitations

- Currently supports only 3 respiratory conditions
- ClinicalBERT uses keyword-based detection (can be enhanced with actual BERT models)
- File uploads are limited by browser and system constraints

## 🔮 Future Enhancements

- Integration with actual ClinicalBERT models
- Support for additional respiratory conditions
- Integration with medical aid APIs
- Advanced NLP for better condition detection
- Multi-language support
- Cloud deployment options

## 🐛 Troubleshooting

### Common Issues

1. **"Module not found" errors**
   - Ensure all dependencies are installed: `pip install -r requirements.txt`

2. **CSV file errors**
   - Verify CSV files are in the correct directory
   - Check file names match exactly (including spaces)

3. **PDF generation fails**
   - Ensure reportlab is properly installed
   - Check file permissions in the working directory

4. **Streamlit won't start**
   - Verify Python version (3.8+)
   - Check if port 8501 is available
   - Try: `streamlit run app.py --server.port 8502`

### Getting Help

- Check the console output for error messages
- Verify all files are present and properly formatted
- Ensure Python environment is correctly configured

## 📄 License

This project is developed for medical documentation assistance. Please ensure compliance with local medical regulations and data protection laws.

## 🤝 Contributing

This is a specialized medical application. Contributions should maintain compliance with medical documentation standards and data privacy requirements.

---

**SaluLink Specialist Aid Documentation App** - Streamlining PMB compliance for respiratory conditions.
