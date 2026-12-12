-- Permanently repairs legacy Phase 1.7 Ref01 dark accent (#111113) so captions/lines are ALWAYS vivid!
UPDATE reference_styles
SET dna_json = REPLACE(dna_json, '"accent":["#111113"', '"accent":["#D4FF00"')
WHERE dna_json LIKE '%"accent":["#111113"%';

UPDATE reference_styles
SET dna_json = REPLACE(dna_json, '"accent": ["#111113"', '"accent": ["#D4FF00"')
WHERE dna_json LIKE '%"accent": ["#111113"%';
