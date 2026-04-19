import pandas as pd
import logging
from io import BytesIO

logger = logging.getLogger(__name__)


class ExcelGenerator:
    def __init__(self, data):
        self.data = data

    def generate_excel(self, file_name):
        """Generate Excel file from transaction data"""
        try:
            df = pd.DataFrame(self.data)
            df.to_excel(file_name, index=False, sheet_name='Transactions')
            logger.info(f"Excel file generated: {file_name}")
            return {'status': 'success', 'file': file_name}
        except Exception as e:
            logger.error(f"Error generating Excel: {str(e)}")
            return {'status': 'error', 'message': str(e)}

    def generate_excel_bytes(self):
        """Generate Excel file as bytes for download"""
        try:
            output = BytesIO()
            df = pd.DataFrame(self.data)
            with pd.ExcelWriter(output, engine='openpyxl') as writer:
                df.to_excel(writer, index=False, sheet_name='Transactions')
            output.seek(0)
            return output.getvalue()
        except Exception as e:
            logger.error(f"Error generating Excel bytes: {str(e)}")
            return None

    def add_summary_sheet(self, excel_data, summary):
        """Add a summary sheet to existing Excel data"""
        try:
            output = BytesIO()
            with pd.ExcelWriter(output, engine='openpyxl') as writer:
                # Write transactions
                df_transactions = pd.DataFrame(self.data)
                df_transactions.to_excel(writer, index=False, sheet_name='Transactions')
                
                # Write summary
                if summary:
                    df_summary = pd.DataFrame([summary])
                    df_summary.to_excel(writer, index=False, sheet_name='Summary')
            
            output.seek(0)
            return output.getvalue()
        except Exception as e:
            logger.error(f"Error adding summary sheet: {str(e)}")
            return None