# Deployment notes

Install required nltk language resources at deployment rather than downloading them during module import. The app rejects uploads over 20 MB, limits processed duration to five minutes, and uses private per-request temporary files. Shared summary audio output was not used by the HTML interface and is no longer written. Transcription still uses the existing external recognition service; obtain informed consent before processing user uploads. Review and upgrade the older Python dependency set before production use. Do not publish request data or credentials.
