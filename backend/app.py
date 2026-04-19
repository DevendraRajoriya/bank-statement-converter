from flask import Flask, request, jsonify, send_file
from werkzeug.utils import secure_filename
import os
import sys
import tempfile
import logging
from dotenv import load_dotenv

# Add backend directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils.pdf_parser import PDFParser
from utils.data_processor import DataProcessor
from utils.excel_generator import ExcelGenerator

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['UPLOAD_FOLDER'] = tempfile.gettempdir()

ALLOWED_EXTENSIONS = {'pdf'}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'message': 'Bank Statement Converter API is running'})


@app.route('/api/convert', methods=['POST'])
def convert_pdf_to_excel():
    """Convert PDF bank statement to Excel"""
    try:
        # Check if file is present in request
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'Only PDF files are allowed'}), 400
        
        # Save uploaded file temporarily
        filename = secure_filename(file.filename)
        temp_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(temp_path)
        
        logger.info(f"Processing file: {filename}")
        
        # Parse PDF
        parser = PDFParser()
        parse_result = parser.parse_pdf(temp_path)
        
        if parse_result['status'] != 'success':
            return jsonify({'error': parse_result.get('message', 'Failed to parse PDF')}), 400
        
        # Process transactions
        processor = DataProcessor()
        process_result = processor.process_transactions(parse_result['transactions'])
        
        # Generate Excel
        generator = ExcelGenerator(process_result['transactions'])
        excel_data = generator.generate_excel_bytes()
        
        if excel_data is None:
            return jsonify({'error': 'Failed to generate Excel file'}), 500
        
        # Clean up temp file
        os.remove(temp_path)
        
        # Return Excel file
        output_filename = f"{os.path.splitext(filename)[0]}.xlsx"
        
        return send_file(
            tempfile.NamedTemporaryFile(delete=False, suffix='.xlsx'),
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            as_attachment=True,
            download_name=output_filename
        )
        
    except Exception as e:
        logger.error(f"Error converting PDF: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/preview', methods=['POST'])
def preview_pdf():
    """Preview extracted data from PDF without generating Excel"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'Only PDF files are allowed'}), 400
        
        # Save uploaded file temporarily
        filename = secure_filename(file.filename)
        temp_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(temp_path)
        
        logger.info(f"Previewing file: {filename}")
        
        # Parse PDF
        parser = PDFParser()
        parse_result = parser.parse_pdf(temp_path)
        
        if parse_result['status'] != 'success':
            return jsonify({'error': parse_result.get('message', 'Failed to parse PDF')}), 400
        
        # Process transactions
        processor = DataProcessor()
        process_result = processor.process_transactions(parse_result['transactions'])
        
        # Clean up temp file
        os.remove(temp_path)
        
        return jsonify({
            'status': 'success',
            'bank_type': parse_result['bank_type'],
            'total_transactions': process_result['total_processed'],
            'summary': process_result['summary'],
            'transactions': process_result['transactions'][:10],  # Return first 10 for preview
            'validation_errors': process_result['validation_errors']
        })
        
    except Exception as e:
        logger.error(f"Error previewing PDF: {str(e)}")
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('DEBUG', 'False').lower() == 'true'
    app.run(host='0.0.0.0', port=port, debug=debug)
