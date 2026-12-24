from flask import Flask, render_template, request
from pydub import AudioSegment
from pydub.utils import make_chunks
import os
import numpy as np
import librosa
from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from nltk.tokenize import sent_tokenize
from nltk.corpus import stopwords
import speech_recognition as sr
from langdetect import detect

from upload_safety import private_upload

app = Flask(__name__, static_url_path='/static')
app.config['MAX_CONTENT_LENGTH'] = 20 * 1024 * 1024

@app.after_request
def prevent_cache(response):
    response.headers['Cache-Control'] = 'no-store'
    return response

def preprocess_audio(file_path):
    audio = AudioSegment.from_file(file_path)
    audio = audio.set_channels(1)
    audio = audio.set_frame_rate(16000)
    return audio

def extract_features(audio):
    audio_array = np.array(audio.get_array_of_samples()) / (2**15)
    mfccs = librosa.feature.mfcc(y=audio_array, sr=audio.frame_rate, n_mfcc=13)
    delta = librosa.feature.delta(mfccs)
    delta_delta = librosa.feature.delta(mfccs, order=2)
    features = np.vstack([mfccs, delta, delta_delta])
    return features.T

def cluster_audio(features):
    kmeans = KMeans(n_clusters=2, random_state=0)
    clusters = kmeans.fit_predict(features)
    return clusters

def generate_summary(transcription):
    # Split the transcription into sentences
    sentences = sent_tokenize(transcription)
    
    # Calculate the number of sentences to include in the summary (you can adjust this as needed)
    num_sentences = min(3, len(sentences))
    
    # Select the top sentences based on their importance (you can use various techniques here)
    important_sentences = sentences[:num_sentences]
    
    # Join the important sentences to form the summary
    summary = ' '.join(important_sentences)
    
    return summary


def transcribe_audio(scratch, audio):
    # Initialize recognizer

    chunks = make_chunks(audio, 2000)
    text = ""
    for i, chunk in enumerate(chunks):
        chunkName = str(scratch / f"chunk-{i}.wav")
        chunk.export(chunkName, format="wav")
        file = chunkName
        recognizer = sr.Recognizer()

        # Load audio file
        with sr.AudioFile(file) as source:
            audio_data = recognizer.record(source)

        # Recognize speech using Google Web Speech API
        try:
            text += recognizer.recognize_google(audio_data)
        except sr.UnknownValueError:
            print("Google Web Speech API could not understand the audio")
        except sr.RequestError:
            print("Could not request speech recognition results")
    return text

def identify_language(audio_text):
    try:
        language = detect(audio_text)
        return language
    except:
        return "Language detection failed"

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        file = request.files.get('file')
        if file and file.filename:
            try:
                with private_upload(file) as (file_path, scratch):
                    audio = preprocess_audio(str(file_path))
                    # Bound decomposed work independently of compressed upload size.
                    if len(audio) > 5 * 60 * 1000:
                        return "Audio exceeds five-minute limit", 413
                    features = extract_features(audio)
                    clusters = cluster_audio(features)
                    audio_text = transcribe_audio(scratch, audio)
                    summary = generate_summary(audio_text)
                    language = identify_language(audio_text)
            except ValueError:
                return "Invalid audio upload", 400
            return render_template('index.html', transcription=audio_text, summary=summary, language=language)
    return render_template('index.html', summary=None, language=None)


if __name__ == '__main__':
    app.run(debug=False)
