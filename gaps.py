from collections import Counter

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def rank_gaps(syllabus_skills, jd_skills, threshold=0.6):
    counts = Counter(s for skills in jd_skills for s in set(skills))
    industry = list(counts)

    vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4))
    vec.fit(syllabus_skills + industry)
    sims = cosine_similarity(vec.transform(industry), vec.transform(syllabus_skills))
    best = sims.max(axis=1)
    closest = sims.argmax(axis=1)

    rows = []
    for i, skill in enumerate(industry):
        rows.append({
            "Skill": skill,
            "JDs asking": counts[skill],
            "% of JDs": round(100 * counts[skill] / len(jd_skills)),
            "Status": "Covered" if best[i] >= threshold else "Gap",
            "Closest in syllabus": syllabus_skills[closest[i]],
            "Match": round(float(best[i]), 2),
        })
    return pd.DataFrame(rows).sort_values("JDs asking", ascending=False)