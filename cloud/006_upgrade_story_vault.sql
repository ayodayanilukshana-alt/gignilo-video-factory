-- Retires trivial/shallow topics so the factory picks ONLY gripping, high-value documentary stories!
UPDATE vf_source_facts
SET used = 99
WHERE title IN (
    'Post-it Note', 'QWERTY', 'Touchscreen', 'Remote work', 'Freelancer',
    'Gig economy', 'Bystander effect', 'Containerization'
) OR length(extract) < 500;

-- Ensure Ref01 accent is bright vivid lime (never dark #111113)
UPDATE reference_styles
SET dna_json = REPLACE(dna_json, '"accent":["#111113"', '"accent":["#D4FF00"')
WHERE dna_json LIKE '%"accent":["#111113"%';
