SELECT * FROM job_postings_fact LIMIT 10;

SELECT *
FROM company_dim

SELECT *
FROM skills_job_dim

SELECT *
FROM skills_dim

SELECT
	job_title_short,
	COUNT(*) AS demand_jobs
FROM job_postings_fact
GROUP BY job_title_short
ORDER BY demand_jobs DESC;

SELECT
	skills,
	COUNT(*) AS demand_skill
FROM skills_job_dim 
	

