import os
import json
import requests
from flask import Flask, request, jsonify, send_file, render_template
from flask_cors import CORS
from bs4 import BeautifulSoup
import google.generativeai as genai
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
import io
from datetime import datetime
from newspaper import Article
import re
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app)

# Configure Google Gemini
genai.configure(api_key=os.getenv('GEMINI_API_KEY'))

class ContentEnhancer:
    def __init__(self):
        self.model = genai.GenerativeModel('gemini-pro')
    
    def extract_content(self, url):
        """Extract content from URL using newspaper3k"""
        try:
            article = Article(url)
            article.download()
            article.parse()
            
            return {
                'title': article.title or 'Untitled',
                'text': article.text,
                'authors': article.authors,
                'publish_date': article.publish_date,
                'url': url,
                'summary': article.summary
            }
        except Exception as e:
            print(f"Error extracting content: {e}")
            return None
    
    def enhance_content(self, content):
        """Use AI to enhance content with additional context and validation"""
        if not content or not content.get('text'):
            return None
            
        prompt = f"""
        Please analyze and enhance the following web content:

        Title: {content.get('title', 'N/A')}
        URL: {content.get('url', 'N/A')}
        
        Original Content:
        {content.get('text', '')[:4000]}  # Limit to avoid token limits
        
        Please provide:
        1. A comprehensive summary of the key points
        2. Additional context and background information that would be valuable
        3. Fact validation and verification notes where applicable
        4. Enhanced content with improved structure and clarity
        5. Key takeaways and insights
        
        Format your response as a structured analysis that would be valuable for a PDF document.
        """
        
        try:
            response = self.model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    max_output_tokens=2000,
                    temperature=0.3
                )
            )
            
            return response.text
        except Exception as e:
            print(f"Error enhancing content: {e}")
            return f"Error enhancing content: {str(e)}"
    
    def generate_pdf(self, original_content, enhanced_content, output_path):
        """Generate a well-formatted PDF with original and enhanced content"""
        try:
            doc = SimpleDocTemplate(output_path, pagesize=A4)
            styles = getSampleStyleSheet()
            story = []
            
            # Title style
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=18,
                spaceAfter=30,
                alignment=TA_CENTER,
                textColor=colors.darkblue
            )
            
            # Subtitle style
            subtitle_style = ParagraphStyle(
                'CustomSubtitle',
                parent=styles['Heading2'],
                fontSize=14,
                spaceAfter=20,
                textColor=colors.darkgreen
            )
            
            # Content style
            content_style = ParagraphStyle(
                'CustomContent',
                parent=styles['Normal'],
                fontSize=11,
                spaceAfter=12,
                alignment=TA_JUSTIFY,
                leftIndent=20,
                rightIndent=20
            )
            
            # Add title
            story.append(Paragraph("AI-Enhanced Content Report", title_style))
            story.append(Spacer(1, 20))
            
            # Add metadata
            story.append(Paragraph("Document Information", subtitle_style))
            story.append(Paragraph(f"<b>Original URL:</b> {original_content.get('url', 'N/A')}", content_style))
            story.append(Paragraph(f"<b>Title:</b> {original_content.get('title', 'N/A')}", content_style))
            story.append(Paragraph(f"<b>Authors:</b> {', '.join(original_content.get('authors', ['Unknown']))}", content_style))
            story.append(Paragraph(f"<b>Generated:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", content_style))
            story.append(Spacer(1, 20))
            
            # Add original content
            story.append(Paragraph("Original Content Summary", subtitle_style))
            original_text = original_content.get('text', 'No content available')
            if len(original_text) > 1500:
                original_text = original_text[:1500] + "..."
            story.append(Paragraph(original_text.replace('\n', '<br/>'), content_style))
            story.append(PageBreak())
            
            # Add enhanced content
            story.append(Paragraph("AI-Enhanced Analysis", subtitle_style))
            enhanced_text = enhanced_content.replace('\n', '<br/>')
            story.append(Paragraph(enhanced_text, content_style))
            
            # Build PDF
            doc.build(story)
            return True
            
        except Exception as e:
            print(f"Error generating PDF: {e}")
            return False

# Initialize the enhancer
enhancer = ContentEnhancer()

@app.route('/')
def index():
    """Serve the main page"""
    return render_template('index.html')

@app.route('/api/enhance', methods=['POST'])
def enhance_content():
    """API endpoint to enhance content from URL"""
    try:
        data = request.get_json()
        url = data.get('url')
        
        if not url:
            return jsonify({'error': 'URL is required'}), 400
        
        # Extract content
        content = enhancer.extract_content(url)
        if not content:
            return jsonify({'error': 'Failed to extract content from URL'}), 400
        
        # Enhance content
        enhanced = enhancer.enhance_content(content)
        if not enhanced:
            return jsonify({'error': 'Failed to enhance content'}), 500
        
        return jsonify({
            'success': True,
            'original': content,
            'enhanced': enhanced
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/generate-pdf', methods=['POST'])
def generate_pdf():
    """API endpoint to generate PDF"""
    try:
        data = request.get_json()
        original_content = data.get('original')
        enhanced_content = data.get('enhanced')
        
        if not original_content or not enhanced_content:
            return jsonify({'error': 'Both original and enhanced content are required'}), 400
        
        # Generate PDF
        pdf_filename = f"enhanced_content_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        pdf_path = f"static/{pdf_filename}"
        
        success = enhancer.generate_pdf(original_content, enhanced_content, pdf_path)
        
        if success:
            return jsonify({
                'success': True,
                'pdf_url': f"/static/{pdf_filename}",
                'filename': pdf_filename
            })
        else:
            return jsonify({'error': 'Failed to generate PDF'}), 500
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/static/<filename>')
def download_pdf(filename):
    """Serve generated PDF files"""
    try:
        return send_file(f"static/{filename}", as_attachment=True)
    except Exception as e:
        return jsonify({'error': 'File not found'}), 404

if __name__ == '__main__':
    # Create static directory if it doesn't exist
    os.makedirs('static', exist_ok=True)
    app.run(debug=True, host='0.0.0.0', port=5000)
