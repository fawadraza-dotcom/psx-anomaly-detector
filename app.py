import os
import pandas as pd
from flask import Flask, render_template, request, redirect, url_for, flash
from werkzeug.utils import secure_filename
from tactical_engine import TacticalEngine, AnomalySignal
from data_fetcher import DataFetcher

app = Flask(__name__)
app.secret_key = "supersecretkey"

# Use /tmp for Vercel compatibility (read-only filesystem elsewhere)
if os.environ.get('VERCEL'):
    app.config['UPLOAD_FOLDER'] = '/tmp/uploads'
else:
    app.config['UPLOAD_FOLDER'] = 'uploads'

app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

ALLOWED_EXTENSIONS = {'csv'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def process_dataframe(df):
    """Orchestrates analysis on a DataFrame."""
    signals = []
    engine = TacticalEngine()
    for symbol in df['symbol'].unique():
        symbol_df = df[df['symbol'] == symbol]
        if len(symbol_df) >= 2:
            signals.append(engine.evaluate(symbol_df, symbol))
    return sorted(signals, key=lambda x: x.score, reverse=True)

@app.route('/')
def index():
    # Pre-defined popular symbols for live scan (Verified active on Yahoo Finance)
    popular_symbols = ['LUCK', 'SYS', 'OGDC', 'PPL', 'MCB', 'TRG']
    return render_template('index.html', popular_symbols=popular_symbols)

@app.route('/scan/<symbol>')
def scan_symbol(symbol):
    try:
        df = DataFetcher.get_symbol_data(symbol.upper())
        results = process_dataframe(df)
        return render_template('results.html', results=results, live=True, symbol=symbol.upper())
    except Exception as e:
        flash(f'Error fetching live data for {symbol}: {str(e)}')
        return redirect(url_for('index'))

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        flash('No file part')
        return redirect(request.url)
    
    file = request.files['file']
    if file.filename == '' :
        flash('No selected file')
        return redirect(request.url)
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        try:
            df = pd.read_csv(filepath)
            results = process_dataframe(df)
            return render_template('results.html', results=results)
        except Exception as e:
            flash(f'Error processing file: {str(e)}')
            return redirect(url_for('index'))
            
    flash('Invalid file type. Please upload a CSV.')
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True, port=5001)
