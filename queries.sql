-- SQL analysis of the postings. Run with:  python run_sql.py

-- Q1. How many postings came from each source?
SELECT source, COUNT(*) AS postings
FROM postings
GROUP BY source
ORDER BY postings DESC, source;

-- Q2. Which 10 companies have the most postings?
SELECT company, COUNT(*) AS postings
FROM postings
GROUP BY company
ORDER BY postings DESC, company
LIMIT 10;

-- Q3. What percent of postings mention SQL in the description?
SELECT ROUND(100 * AVG(CASE WHEN description LIKE '%SQL%' THEN 1.0 ELSE 0 END), 1) AS pct
FROM postings;

-- Q4. How many postings are there for each type of role?
SELECT CASE WHEN lower(title) LIKE '%engineer%' THEN 'Engineering'
            WHEN lower(title) LIKE '%scien%' THEN 'Science'
            ELSE 'Analytics/Other' END AS role,
       COUNT(*) AS postings
FROM postings
GROUP BY role
ORDER BY postings DESC, role;

-- Q5. What are the top 3 skills for each type of role, and what share of that role asks for them?
WITH roles AS (
    SELECT id, CASE WHEN lower(title) LIKE '%engineer%' THEN 'Engineering'
            WHEN lower(title) LIKE '%scien%' THEN 'Science'
            ELSE 'Analytics/Other' END AS role
    FROM postings
),
role_sizes AS (
    SELECT role, COUNT(*) AS total FROM roles GROUP BY role
),
counts AS (
    SELECT r.role, ps.skill, COUNT(*) AS postings,
           RANK() OVER (PARTITION BY r.role ORDER BY COUNT(*) DESC) AS rnk
    FROM roles r
    JOIN posting_skills ps ON ps.posting_id = r.id
    WHERE ps.method = 'keyword'
    GROUP BY r.role, ps.skill
)
SELECT c.role, c.skill, c.postings, ROUND(100.0 * c.postings / s.total) AS pct, c.rnk
FROM counts c
JOIN role_sizes s ON s.role = c.role
WHERE c.rnk <= 3
ORDER BY c.role, c.rnk, c.skill;
