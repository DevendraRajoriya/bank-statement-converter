import unittest
from unittest.mock import Mock, patch, mock_open
import tempfile
import os

from backend.utils.pdf_parser import PDFParser
from backend.utils.data_processor import DataProcessor
from backend.utils.excel_generator import ExcelGenerator


class TestPDFParser(unittest.TestCase):
    def setUp(self):
        self.parser = PDFParser()
    
    def test_parse_date_valid_formats(self):
        """Test parsing various date formats"""
        test_cases = [
            ('01-01-2024', '2024-01-01'),
            ('01/01/2024', '2024-01-01'),
            ('2024-01-01', '2024-01-01'),
            ('01-Jan-2024', '2024-01-01'),
        ]
        
        for input_date, expected in test_cases:
            result = self.parser.parse_date(input_date)
            self.assertEqual(result, expected, f"Failed for date format: {input_date}")
    
    def test_parse_date_invalid(self):
        """Test parsing invalid date returns None"""
        result = self.parser.parse_date('invalid-date')
        self.assertIsNone(result)
    
    def test_parse_amount_valid(self):
        """Test parsing various amount formats"""
        test_cases = [
            ('100.50', 100.50),
            ('1,000.50', 1000.50),
            ('-100.50', -100.50),
            ('100', 100.0),
        ]
        
        for input_amount, expected in test_cases:
            result = self.parser.parse_amount(input_amount)
            self.assertEqual(result, expected, f"Failed for amount: {input_amount}")
    
    def test_parse_amount_invalid(self):
        """Test parsing invalid amount returns None"""
        result = self.parser.parse_amount('invalid')
        self.assertIsNone(result)
    
    def test_parse_row_valid(self):
        """Test parsing a valid row"""
        row = ['01-01-2024', 'Test Description', '100.50', '1000.00']
        result = self.parser.parse_row(row)
        
        self.assertIsNotNone(result)
        self.assertEqual(result['date'], '2024-01-01')
        self.assertEqual(result['description'], 'Test Description')
        self.assertEqual(result['amount'], 100.50)
        self.assertEqual(result['balance'], 1000.00)
        self.assertEqual(result['type'], 'CREDIT')
    
    def test_parse_row_negative_amount(self):
        """Test parsing row with negative amount"""
        row = ['01-01-2024', 'Test Description', '-100.50', '900.00']
        result = self.parser.parse_row(row)
        
        self.assertIsNotNone(result)
        self.assertEqual(result['type'], 'DEBIT')
    
    def test_parse_row_missing_data(self):
        """Test parsing row with missing data returns None"""
        row = ['01-01-2024', '', '100.50']
        result = self.parser.parse_row(row)
        self.assertIsNone(result)


class TestDataProcessor(unittest.TestCase):
    def setUp(self):
        self.processor = DataProcessor()
    
    def test_validate_and_clean_transaction(self):
        """Test transaction validation and cleaning"""
        transaction = {
            'date': '2024-01-01',
            'description': '  Test   Description  ',
            'amount': '100.50',
            'balance': '1000.00'
        }
        
        result = self.processor.validate_and_clean_transaction(transaction, 0)
        
        self.assertEqual(result['date'], '2024-01-01')
        self.assertEqual(result['description'], 'Test Description')
        self.assertEqual(result['amount'], 100.50)
        self.assertEqual(result['type'], 'CREDIT')
        self.assertEqual(result['category'], 'OTHER')
    
    def test_categorize_transaction_salary(self):
        """Test salary transaction categorization"""
        category = self.processor.categorize_transaction('Salary Credit')
        self.assertEqual(category, 'SALARY')
    
    def test_categorize_transaction_transfer(self):
        """Test transfer transaction categorization"""
        category = self.processor.categorize_transaction('NEFT Transfer')
        self.assertEqual(category, 'TRANSFER')
    
    def test_categorize_transaction_food(self):
        """Test food transaction categorization"""
        category = self.processor.categorize_transaction('Restaurant Payment')
        self.assertEqual(category, 'FOOD')
    
    def test_process_transactions(self):
        """Test processing multiple transactions"""
        transactions = [
            {'date': '2024-01-01', 'description': 'Salary', 'amount': 1000, 'type': 'CREDIT'},
            {'date': '2024-01-02', 'description': 'ATM Withdrawal', 'amount': -100, 'type': 'DEBIT'},
        ]
        
        result = self.processor.process_transactions(transactions)
        
        self.assertEqual(result['status'], 'success')
        self.assertEqual(result['total_processed'], 2)
        self.assertEqual(result['summary']['total_credits'], 1000)
        self.assertEqual(result['summary']['total_debits'], 100)
        self.assertEqual(result['summary']['net_amount'], 900)
    
    def test_generate_summary_empty(self):
        """Test summary generation with no transactions"""
        self.processor.processed_transactions = []
        summary = self.processor.generate_summary()
        
        self.assertEqual(summary['total_transactions'], 0)
        self.assertEqual(summary['total_credits'], 0)
        self.assertEqual(summary['total_debits'], 0)


class TestExcelGenerator(unittest.TestCase):
    def setUp(self):
        self.data = [
            {'date': '2024-01-01', 'description': 'Test', 'amount': 100, 'type': 'CREDIT'},
            {'date': '2024-01-02', 'description': 'Test2', 'amount': 50, 'type': 'DEBIT'},
        ]
        self.generator = ExcelGenerator(self.data)
    
    def test_generate_excel(self):
        """Test Excel file generation"""
        with tempfile.NamedTemporaryFile(suffix='.xlsx', delete=False) as tmp:
            tmp_path = tmp.name
        
        try:
            result = self.generator.generate_excel(tmp_path)
            self.assertEqual(result['status'], 'success')
            self.assertTrue(os.path.exists(tmp_path))
            
            # Verify file can be read
            import pandas as pd
            df = pd.read_excel(tmp_path)
            self.assertEqual(len(df), 2)
        finally:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
    
    def test_generate_excel_bytes(self):
        """Test Excel bytes generation"""
        excel_bytes = self.generator.generate_excel_bytes()
        self.assertIsNotNone(excel_bytes)
        self.assertIsInstance(excel_bytes, bytes)
        self.assertGreater(len(excel_bytes), 0)


if __name__ == '__main__':
    unittest.main()
