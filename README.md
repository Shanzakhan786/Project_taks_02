# AI Content-to-PDF Enhancer

A powerful web application that extracts content from web pages, enhances it using AI, and generates well-formatted PDF documents with enriched and validated content.

## Features

- **Web Content Extraction**: Automatically extracts text, title, authors, and metadata from any web page
- **AI Enhancement**: Uses Google Gemini to add context, validate facts, and improve content quality
- **Fact Validation**: AI-powered fact-checking and verification of claims
- **PDF Generation**: Creates beautifully formatted PDF documents with original and enhanced content
- **Modern UI**: Clean, responsive interface with real-time processing feedback

## Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd Project_taks_02
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**:
   - Copy `env_example.txt` to `.env`
   - Add your Google Gemini API key to the `.env` file:
     ```
     GEMINI_API_KEY=your_gemini_api_key_here
     ```

4. **Run the application**:
   ```bash
   python app.py
   ```

5. **Open your browser** and navigate to `http://localhost:5000`

## Usage

1. **Enter a URL**: Paste the URL of any web page you want to enhance
2. **Click "Enhance Content"**: The AI will analyze and enhance the content
3. **Review Results**: View the original content, enhanced analysis, and metadata
4. **Generate PDF**: Click "Generate PDF" to download a formatted document

## API Endpoints

- `POST /api/enhance`: Enhance content from a URL
- `POST /api/generate-pdf`: Generate PDF from enhanced content
- `GET /static/<filename>`: Download generated PDF files

## Technology Stack

- **Backend**: Flask (Python)
- **AI Integration**: Google Gemini Pro
- **Web Scraping**: BeautifulSoup4, Newspaper3k
- **PDF Generation**: ReportLab
- **Frontend**: Bootstrap 5, HTML5, JavaScript
- **Styling**: Custom CSS with gradients and modern design

## Configuration

The application uses the following environment variables:

- `GEMINI_API_KEY`: Your Google Gemini API key (required)
- `FLASK_ENV`: Flask environment (development/production)
- `FLASK_DEBUG`: Enable/disable debug mode

## Deployment

### Local Development
```bash
python app.py
```

### Production Deployment
```bash
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### Docker Deployment (Optional)
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
```

## Requirements

- Python 3.7+
- OpenAI API key
- Internet connection for web scraping and AI processing

## Features in Detail

### Content Extraction
- Extracts clean text content from web pages
- Identifies article title, authors, and publication date
- Handles various web page structures and formats
- Removes navigation elements and advertisements

### AI Enhancement
- Summarizes key points from the original content
- Adds relevant background context and information
- Validates factual claims where possible
- Provides structured analysis and insights
- Improves readability and organization

### PDF Generation
- Professional formatting with custom styles
- Includes document metadata and source information
- Combines original and enhanced content
- Responsive layout with proper spacing and typography

## Troubleshooting

### Common Issues

1. **Gemini API Key Error**: Ensure your API key is correctly set in the `.env` file
2. **Content Extraction Failed**: Some websites may block automated scraping
3. **PDF Generation Error**: Ensure the `static` directory exists and is writable

### Error Messages

- "Failed to extract content from URL": The web page couldn't be scraped
- "Failed to enhance content": Gemini API error or rate limit
- "Failed to generate PDF": ReportLab PDF generation error

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is open source and available under the MIT License.

## Support

For issues and questions, please create an issue in the repository or contact the development team.