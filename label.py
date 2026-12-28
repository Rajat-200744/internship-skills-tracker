"""Label skills by hand. These labels are the answer key, so do them BEFORE looking at LLM results.

Run:  python label.py          (stop any time with q; it picks up where you left off)
"""
import random
import textwrap

from db import connect, save_skills
from skills import ALL_SKILLS

PRACTICE = 20   # the first 20 are for improving the prompt; the rest are the final test


def queue(con):
    """Same random order every time, so the sample is fair and repeatable."""
    ids = [r[0] for r in con.execute("SELECT id FROM postings ORDER BY first_seen, id")]
    done = {r[0] for r in con.execute("SELECT posting_id FROM processed WHERE method = 'hand'")}
    random.Random(42).shuffle(ids)
    return [i for i in ids if i not in done], len(done)


def main():
    con = connect()
    todo, done = queue(con)
    menu = "   ".join(f"{n}={s}" for n, s in enumerate(ALL_SKILLS, 1))
    for pid in todo:
        p = con.execute("SELECT * FROM postings WHERE id = ?", (pid,)).fetchone()
        print("\n" + "=" * 90 + f"\n#{done + 1}  {p['title']}  ({p['company']})\n" + "=" * 90)
        for line in p["description"].split("\n"):
            print(textwrap.fill(line, 90))
        print("-" * 90 + "\n" + textwrap.fill(menu, 90))
        while True:
            answer = input("\nSkill numbers separated by spaces (Enter = none, s = skip, q = quit): ").strip().lower()
            if answer in ("q", "s"):
                break
            try:
                picks = [int(n) for n in answer.split()]
                if any(not 1 <= n <= len(ALL_SKILLS) for n in picks):
                    raise ValueError
            except ValueError:
                print("Please use numbers from the list.")
                continue
            chosen = [ALL_SKILLS[n - 1] for n in picks]
            save_skills(con, pid, "hand", chosen, "practice" if done < PRACTICE else "test")
            done += 1
            print("Saved:", ", ".join(chosen) or "no skills")
            break
        if answer == "q":
            break
    print(f"\nYou have labeled {done} postings.")


if __name__ == "__main__":
    main()
