"""Measure how well each method matches the reference labels (AI-generated, or a person's if there are any).

For one posting:   truth = {"SQL", "Python"}   predicted = {"SQL", "Excel"}
  true positive  = in both               -> SQL
  false positive = predicted, not true   -> Excel
  false negative = true, not predicted   -> Python

Add those counts up over ALL postings, then:
  precision = TP / (TP + FP)     "when it says a skill is there, how often is it right?"
  recall    = TP / (TP + FN)     "of the skills really there, how many did it find?"
  f1        = 2 * precision * recall / (precision + recall)

Run:  python accuracy.py
"""
import json
from collections import Counter
from pathlib import Path



def score(pairs):
    """`pairs` is a list of (truth_set, predicted_set), one per posting.

    Return {"precision": ..., "recall": ..., "f1": ...}. If a bottom number is 0, use 0.0.
    """
    tp = sum(len(truth & found) for truth, found in pairs)
    fp = sum(len(found - truth) for truth, found in pairs)
    fn = sum(len(truth - found) for truth, found in pairs)
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"precision": precision, "recall": recall, "f1": f1}


def load_pairs(con, method, reference, split=None):
    """Match the reference labels with one method's answers for the same postings."""
    def skills(pid, m):
        return {r[0] for r in con.execute(
            "SELECT skill FROM posting_skills WHERE posting_id = ? AND method = ?", (pid, m))}
    ids = [r[0] for r in con.execute(
        """SELECT a.posting_id FROM processed a JOIN processed b ON b.posting_id = a.posting_id
           WHERE a.method = ? AND a.split IS ? AND b.method = ? ORDER BY a.posting_id""",
        (reference, split, method))]
    return [(skills(i, reference), skills(i, method)) for i in ids]


def main():
    from db import connect, save_skills

    con = connect()
    # Load the AI-generated labels, skipping postings that are not in this database.
    for item in json.loads((Path(__file__).parent / "reference_labels.json").read_text()):
        if con.execute("SELECT 1 FROM postings WHERE id = ?", (item["id"],)).fetchone():
            save_skills(con, item["id"], "ai", item["skills"])

    methods = [r[0] for r in con.execute(
        "SELECT DISTINCT method FROM processed WHERE method NOT IN ('hand', 'ai')")]
    for name, reference, split in (("AI-generated labels", "ai", None), ("hand labels, practice", "hand", "practice"),
                                   ("hand labels, test", "hand", "test")):
        for m in methods:
            pairs = load_pairs(con, m, reference, split)
            if not pairs:
                continue
            print(f"{m} compared with {name}, {len(pairs)} postings: " +
                  ", ".join(f"{k} {v:.0%}" for k, v in score(pairs).items()))
            for word, i, j in (("missed", 0, 1), ("wrongly added", 1, 0)):
                c = Counter(s for p in pairs for s in p[i] - p[j])
                print(f"  {word}: " + (", ".join(f"{s} ({n})" for s, n in c.most_common()) or "nothing"))


if __name__ == "__main__":
    main()
