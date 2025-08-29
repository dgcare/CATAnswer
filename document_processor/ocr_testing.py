"""
OCR Testing Framework for Educational Document Analysis System
Validates OCR accuracy for Chinese text and handwriting recognition
"""

import os
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import logging
from typing import Dict, List, Tuple, Optional
from pathlib import Path
import json
import time
from .ocr_engine import OCREngine

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class OCRTester:
    """Comprehensive OCR testing framework"""
    
    def __init__(self, ocr_engine: OCREngine):
        """
        Initialize OCR tester
        
        Args:
            ocr_engine: Initialized OCR engine instance
        """
        self.ocr_engine = ocr_engine
        self.test_results = {}
        self.test_images_dir = Path("test_images")
        self.test_images_dir.mkdir(exist_ok=True)
        
        logger.info("OCR Tester initialized")
    
    def create_test_images(self) -> Dict[str, str]:
        """
        Create test images with known text for validation
        
        Returns:
            Dictionary mapping test type to image path
        """
        test_images = {}
        
        # Test 1: Traditional Chinese text
        traditional_chinese = self._create_chinese_text_image(
            "Traditional Chinese Test",
            "這是繁體中文測試。\n包含數學題目：\n2 + 3 = 5\n\n科學概念：\n光合作用是植物製造食物的過程。",
            "traditional_chinese_test.png"
        )
        test_images['traditional_chinese'] = traditional_chinese
        
        # Test 2: Simplified Chinese text
        simplified_chinese = self._create_chinese_text_image(
            "Simplified Chinese Test",
            "这是简体中文测试。\n包含数学题目：\n15 × 4 = 60\n\n历史知识：\n秦始皇统一了中国。",
            "simplified_chinese_test.png"
        )
        test_images['simplified_chinese'] = simplified_chinese
        
        # Test 3: Mixed Chinese and English
        mixed_text = self._create_chinese_text_image(
            "Mixed Language Test",
            "混合語言測試 Mixed Language Test\n\n數學 Mathematics:\n面積 = 長 × 寬\nArea = Length × Width\n\n科學 Science:\n重力 Gravity = 9.8 m/s²",
            "mixed_language_test.png"
        )
        test_images['mixed_text'] = mixed_text
        
        # Test 4: Handwritten simulation (using different fonts to simulate handwriting)
        handwritten_sim = self._create_handwritten_simulation(
            "Handwritten Simulation Test",
            "手寫字體模擬\n\n數學計算：\n25 + 18 = 43\n\n科學筆記：\n細胞是生命的基本單位",
            "handwritten_simulation.png"
        )
        test_images['handwritten_simulation'] = handwritten_sim
        
        # Test 5: Complex educational content
        educational_content = self._create_chinese_text_image(
            "Educational Content Test",
            "教育內容測試\n\n數學題目：\n解方程：2x + 5 = 13\n解：x = 4\n\n物理概念：\n牛頓第二定律：F = ma\n力 = 質量 × 加速度",
            "educational_content.png"
        )
        test_images['educational_content'] = educational_content
        
        logger.info(f"Created {len(test_images)} test images")
        return test_images
    
    def _create_chinese_text_image(self, title: str, text: str, filename: str) -> str:
        """Create image with Chinese text"""
        # Create image with white background
        img = Image.new('RGB', (800, 600), color='white')
        draw = ImageDraw.Draw(img)
        
        try:
            # Try to use a Chinese font if available
            font = ImageFont.truetype("/System/Library/Fonts/PingFang.ttc", 24)
        except:
            try:
                # Fallback to other Chinese fonts
                font = ImageFont.truetype("/System/Library/Fonts/STHeiti Light.ttc", 24)
            except:
                # Use default font if no Chinese fonts available
                font = ImageFont.load_default()
                logger.warning("No Chinese fonts found, using default font")
        
        # Draw title
        draw.text((50, 50), title, fill='black', font=font)
        
        # Draw main text with line breaks
        y_position = 100
        for line in text.split('\n'):
            if line.strip():
                draw.text((50, y_position), line, fill='black', font=font)
                y_position += 40
        
        # Save image
        filepath = self.test_images_dir / filename
        img.save(filepath)
        return str(filepath)
    
    def _create_handwritten_simulation(self, title: str, text: str, filename: str) -> str:
        """Create image simulating handwritten text"""
        img = Image.new('RGB', (800, 600), color='white')
        draw = ImageDraw.Draw(img)
        
        try:
            # Try to use a handwriting-style font
            font = ImageFont.truetype("/System/Library/Fonts/STHeiti Light.ttc", 20)
        except:
            font = ImageFont.load_default()
        
        # Draw title
        draw.text((50, 50), title, fill='black', font=font)
        
        # Draw text with slight variations to simulate handwriting
        y_position = 100
        for line in text.split('\n'):
            if line.strip():
                # Add slight random offset to simulate handwriting
                x_offset = np.random.randint(-5, 5)
                y_offset = np.random.randint(-3, 3)
                draw.text((50 + x_offset, y_position + y_offset), line, fill='black', font=font)
                y_position += 35
        
        # Save image
        filepath = self.test_images_dir / filename
        img.save(filepath)
        return str(filepath)
    
    def run_ocr_tests(self, test_images: Dict[str, str]) -> Dict[str, any]:
        """
        Run OCR tests on all test images
        
        Args:
            test_images: Dictionary of test images
            
        Returns:
            Test results with accuracy metrics
        """
        results = {}
        start_time = time.time()
        
        for test_type, image_path in test_images.items():
            logger.info(f"Testing OCR for: {test_type}")
            
            try:
                # Process image with OCR
                ocr_result = self.ocr_engine.process_image_file(image_path)
                
                # Calculate accuracy metrics
                accuracy_metrics = self._calculate_accuracy_metrics(test_type, ocr_result)
                
                results[test_type] = {
                    'image_path': image_path,
                    'ocr_result': ocr_result,
                    'accuracy_metrics': accuracy_metrics,
                    'success': True
                }
                
                logger.info(f"OCR test completed for {test_type}: {accuracy_metrics['overall_accuracy']:.2f}%")
                
            except Exception as e:
                logger.error(f"OCR test failed for {test_type}: {e}")
                results[test_type] = {
                    'image_path': image_path,
                    'error': str(e),
                    'success': False
                }
        
        total_time = time.time() - start_time
        results['test_summary'] = {
            'total_tests': len(test_images),
            'successful_tests': sum(1 for r in results.values() if r.get('success', False)),
            'total_time': total_time,
            'average_time_per_test': total_time / len(test_images) if test_images else 0
        }
        
        return results
    
    def _calculate_accuracy_metrics(self, test_type: str, ocr_result: Dict[str, any]) -> Dict[str, any]:
        """Calculate accuracy metrics for OCR results"""
        if 'error' in ocr_result:
            return {'overall_accuracy': 0, 'error': ocr_result['error']}
        
        # Define expected text for each test type
        expected_texts = {
            'traditional_chinese': "這是繁體中文測試。包含數學題目：2 + 3 = 5科學概念：光合作用是植物製造食物的過程。",
            'simplified_chinese': "这是简体中文测试。包含数学题目：15 × 4 = 60历史知识：秦始皇统一了中国。",
            'mixed_text': "混合語言測試 Mixed Language Test數學 Mathematics:面積 = 長 × 寬Area = Length × Width科學 Science:重力 Gravity = 9.8 m/s²",
            'handwritten_simulation': "手寫字體模擬數學計算：25 + 18 = 43科學筆記：細胞是生命的基本單位",
            'educational_content': "教育內容測試數學題目：解方程：2x + 5 = 13解：x = 4物理概念：牛頓第二定律：F = ma力 = 質量 × 加速度"
        }
        
        expected_text = expected_texts.get(test_type, "")
        if not expected_text:
            return {'overall_accuracy': 0, 'error': 'Unknown test type'}
        
        # Get OCR text (combine both engines)
        ocr_text = ocr_result.get('combined_text', '')
        
        # Calculate character-level accuracy
        char_accuracy = self._calculate_character_accuracy(expected_text, ocr_text)
        
        # Calculate word-level accuracy
        word_accuracy = self._calculate_word_accuracy(expected_text, ocr_text)
        
        # Calculate confidence score
        confidence = ocr_result.get('confidence', 0)
        
        return {
            'overall_accuracy': (char_accuracy + word_accuracy) / 2,
            'character_accuracy': char_accuracy,
            'word_accuracy': word_accuracy,
            'confidence_score': confidence,
            'expected_text': expected_text,
            'ocr_text': ocr_text,
            'text_length_ratio': len(ocr_text) / len(expected_text) if expected_text else 0
        }
    
    def _calculate_character_accuracy(self, expected: str, actual: str) -> float:
        """Calculate character-level accuracy"""
        if not expected or not actual:
            return 0.0
        
        # Normalize text (remove spaces, punctuation for comparison)
        expected_norm = ''.join(c for c in expected if c.isalnum())
        actual_norm = ''.join(c for c in actual if c.isalnum())
        
        if not expected_norm:
            return 0.0
        
        # Calculate Levenshtein distance
        distance = self._levenshtein_distance(expected_norm, actual_norm)
        accuracy = max(0, 1 - distance / len(expected_norm))
        
        return accuracy * 100
    
    def _calculate_word_accuracy(self, expected: str, actual: str) -> float:
        """Calculate word-level accuracy"""
        if not expected or not actual:
            return 0.0
        
        # Split into words (Chinese characters are treated as individual words)
        expected_words = list(expected.replace(' ', ''))
        actual_words = list(actual.replace(' ', ''))
        
        if not expected_words:
            return 0.0
        
        # Calculate word-level similarity
        correct_words = sum(1 for word in expected_words if word in actual_words)
        accuracy = correct_words / len(expected_words)
        
        return accuracy * 100
    
    def _levenshtein_distance(self, s1: str, s2: str) -> int:
        """Calculate Levenshtein distance between two strings"""
        if len(s1) < len(s2):
            return self._levenshtein_distance(s2, s1)
        
        if len(s2) == 0:
            return len(s1)
        
        previous_row = list(range(len(s2) + 1))
        for i, c1 in enumerate(s1):
            current_row = [i + 1]
            for j, c2 in enumerate(s2):
                insertions = previous_row[j + 1] + 1
                deletions = current_row[j] + 1
                substitutions = previous_row[j] + (c1 != c2)
                current_row.append(min(insertions, deletions, substitutions))
            previous_row = current_row
        
        return previous_row[-1]
    
    def generate_test_report(self, test_results: Dict[str, any]) -> str:
        """
        Generate comprehensive test report
        
        Args:
            test_results: Results from OCR tests
            
        Returns:
            Formatted test report
        """
        report = []
        report.append("=" * 80)
        report.append("OCR TESTING REPORT - Educational Document Analysis System")
        report.append("=" * 80)
        report.append("")
        
        # Test summary
        summary = test_results.get('test_summary', {})
        report.append(f"TEST SUMMARY:")
        report.append(f"  Total Tests: {summary.get('total_tests', 0)}")
        report.append(f"  Successful: {summary.get('successful_tests', 0)}")
        report.append(f"  Total Time: {summary.get('total_time', 0):.2f} seconds")
        report.append(f"  Avg Time/Test: {summary.get('average_time_per_test', 0):.2f} seconds")
        report.append("")
        
        # Individual test results
        for test_type, result in test_results.items():
            if test_type == 'test_summary':
                continue
            
            report.append(f"TEST: {test_type.upper()}")
            report.append("-" * 40)
            
            if result.get('success', False):
                metrics = result.get('accuracy_metrics', {})
                report.append(f"  Overall Accuracy: {metrics.get('overall_accuracy', 0):.2f}%")
                report.append(f"  Character Accuracy: {metrics.get('character_accuracy', 0):.2f}%")
                report.append(f"  Word Accuracy: {metrics.get('word_accuracy', 0):.2f}%")
                report.append(f"  Confidence Score: {metrics.get('confidence_score', 0):.2f}")
                report.append(f"  Text Length Ratio: {metrics.get('text_length_ratio', 0):.2f}")
                
                # Show OCR text preview
                ocr_text = metrics.get('ocr_text', '')[:100]
                if len(ocr_text) > 100:
                    ocr_text += "..."
                report.append(f"  OCR Text Preview: {ocr_text}")
                
            else:
                report.append(f"  Status: FAILED")
                report.append(f"  Error: {result.get('error', 'Unknown error')}")
            
            report.append("")
        
        # Recommendations
        report.append("RECOMMENDATIONS:")
        report.append("-" * 40)
        
        overall_accuracy = 0
        successful_tests = 0
        
        for test_type, result in test_results.items():
            if test_type == 'test_summary':
                continue
            
            if result.get('success', False):
                accuracy = result.get('accuracy_metrics', {}).get('overall_accuracy', 0)
                overall_accuracy += accuracy
                successful_tests += 1
        
        if successful_tests > 0:
            avg_accuracy = overall_accuracy / successful_tests
            report.append(f"  Average Accuracy: {avg_accuracy:.2f}%")
            
            if avg_accuracy >= 90:
                report.append("  ✅ OCR system is ready for production use")
            elif avg_accuracy >= 80:
                report.append("  ⚠️  OCR system needs minor improvements before production")
            elif avg_accuracy >= 70:
                report.append("  ⚠️  OCR system needs significant improvements before production")
            else:
                report.append("  ❌ OCR system is not ready for production use")
        else:
            report.append("  ❌ No successful tests to evaluate")
        
        report.append("")
        report.append("=" * 80)
        
        return "\n".join(report)
    
    def save_test_results(self, test_results: Dict[str, any], filename: str = "ocr_test_results.json"):
        """Save test results to JSON file"""
        filepath = self.test_images_dir / filename
        
        # Convert numpy types to native Python types for JSON serialization
        def convert_numpy_types(obj):
            if isinstance(obj, np.integer):
                return int(obj)
            elif isinstance(obj, np.floating):
                return float(obj)
            elif isinstance(obj, np.ndarray):
                return obj.tolist()
            elif isinstance(obj, dict):
                return {key: convert_numpy_types(value) for key, value in obj.items()}
            elif isinstance(obj, list):
                return [convert_numpy_types(item) for item in obj]
            else:
                return obj
        
        converted_results = convert_numpy_types(test_results)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(converted_results, f, ensure_ascii=False, indent=2)
        
        logger.info(f"Test results saved to: {filepath}")
        return str(filepath)

def run_ocr_validation():
    """Main function to run OCR validation tests"""
    logger.info("Starting OCR validation tests...")
    
    try:
        # Initialize OCR engine
        ocr_engine = OCREngine()
        
        # Initialize tester
        tester = OCRTester(ocr_engine)
        
        # Create test images
        logger.info("Creating test images...")
        test_images = tester.create_test_images()
        
        # Run OCR tests
        logger.info("Running OCR tests...")
        test_results = tester.run_ocr_tests(test_images)
        
        # Generate and display report
        report = tester.generate_test_report(test_results)
        print(report)
        
        # Save results
        results_file = tester.save_test_results(test_results)
        logger.info(f"OCR validation completed. Results saved to: {results_file}")
        
        return test_results
        
    except Exception as e:
        logger.error(f"OCR validation failed: {e}")
        return None

if __name__ == "__main__":
    run_ocr_validation()
