
import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def calculate_similarity(resume_text, job_text):

    if not resume_text or not job_text:
        return 0

    # Convert text to lowercase
    resume_text = resume_text.lower()
    job_text = job_text.lower()

    # Clean unnecessary special characters
    resume_text = re.sub(r'[^a-z0-9+#.\s]', ' ', resume_text)
    job_text = re.sub(r'[^a-z0-9+#.\s]', ' ', job_text)

    texts = [
        resume_text.strip(),
        job_text.strip()
    ]

    try:
        vectorizer = TfidfVectorizer(
            stop_words='english',
            ngram_range=(1, 2),
            token_pattern=r'(?u)\b\w[\w+#.]*\b',
            sublinear_tf=True
        )

        vectors = vectorizer.fit_transform(texts)

        similarity = cosine_similarity(
            vectors[0],
            vectors[1]
        )[0][0]

        return round(float(similarity) * 100, 2)

    except ValueError:
        return 0
