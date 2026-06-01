import io
import requests
from flask import Flask, render_template, request, send_file
from bs4 import BeautifulSoup
from docx import Document
from htmldocx import HtmlToDocx
from urllib.parse import urljoin

app = Flask(__name__)

def get_clean_html(url):
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 1. Content Detection Selectors
        content_selectors = [
            {'id': 'main'},                        # W3Schools
            {'class_': 'article-page_all'},         # GeeksforGeeks
            {'class_': 'post-content'},             # WordPress
            {'class_': 'entry-content'},            # Documentation
            {'id': 'article-body'},                 # News
            {'class_': 'caas-body'},                # Yahoo/TechCrunch
            {'id': 'content'},                     # Generic
            {'class_': 'content'},                  # Generic
            {'tag': 'article'},                     # HTML5 Standard
            {'tag': 'main'}                         # HTML5 Standard
        ]
        
        main_content = None
        for selector in content_selectors:
            if 'id' in selector:
                main_content = soup.find(id=selector['id'])
            elif 'class_' in selector:
                main_content = soup.find(class_=selector['class_'])
            elif 'tag' in selector:
                main_content = soup.find(selector['tag'])
            if main_content:
                break

        if main_content:
            # --- IMAGE FIX ---
            for img in main_content.find_all('img'):
                # Handle standard src
                if img.get('src'):
                    img['src'] = urljoin(url, img['src'])
                # Handle Lazy Loading (data-src)
                if img.get('data-src'):
                    img['src'] = urljoin(url, img.get('data-src'))
                # Handle GFG specific lazy loading attributes
                if img.get('data-original'):
                    img['src'] = urljoin(url, img.get('data-original'))

            # --- JUNK REMOVAL ---
            # Remove scripts, styles, ads, and navigation
            for tag in main_content.find_all(["svg", "script", "style", "ins", "iframe", "nav", "footer", "aside"]):
                tag.decompose()
            
            # Remove specific UI junk classes
            junk_classes = ['nextprev', 'w3-clear', 'user-profile-icon', 'w3-edit-buttons', 'sideBar', 'extra-content']
            for cls in junk_classes:
                for element in main_content.find_all(class_=cls):
                    element.decompose()
            
            # Remove "Try it Yourself" or similar buttons
            for btn in main_content.find_all("a"):
                if btn.text and ("Try it" in btn.text or "Run Code" in btn.text):
                    btn.decompose()
            
            return main_content.decode_contents()
    except Exception as e:
        return f"<p style='color:red;'>Error scraping {url}: {str(e)}</p>"
        
    return f"<p style='color:orange;'>Could not find main content for: {url}</p>"

@app.route('/', methods=['GET', 'POST'])
def index():
    project_notes = []
    urls_input = ""
    if request.method == 'POST':
        urls_input = request.form.get('urls', '')
        url_list = urls_input.split('\n')
        for url in url_list:
            url = url.strip()
            if url:
                clean_content = get_clean_html(url)
                project_notes.append({
                    'url': url,
                    'content': clean_content
                })
                
    return render_template('index1.html', project_notes=project_notes, urls_input=urls_input)

@app.route('/download/docx', methods=['POST'])
def download_docx():
    # FIXED: Grab form variable name match 'notes_data' sent by the HTML page template form
    html_content = request.form.get('notes_data')
    if not html_content:
        return "No content provided", 400

    soup = BeautifulSoup(html_content, 'html.parser')
    
    # 1. Prevent 'href' crash by unwrapping links
    for a in soup.find_all('a'):
        a.unwrap() 

    # 2. Prevent Table IndexError crash
    for table in soup.find_all('table'):
        table.decompose() 

    document = Document()
    new_parser = HtmlToDocx()
    
    try:
        new_parser.add_html_to_document(soup.decode_contents(), document)
        
        f = io.BytesIO()
        document.save(f)
        f.seek(0)
        
        return send_file(
            f,
            as_attachment=True,
            download_name='Universal_Notes.docx',
            mimetype='application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        )
    except Exception as e:
        return f"Error generating document: {str(e)}", 500

if __name__ == '__main__':
    app.run(debug=True)