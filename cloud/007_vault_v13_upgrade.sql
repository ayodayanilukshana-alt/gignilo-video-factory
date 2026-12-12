-- Retire short legacy Toy Story 2 summary so the rich 1998 rm -rf deletion & home backup story is used!
UPDATE vf_source_facts
SET used = 99
WHERE url = 'https://en.wikipedia.org/wiki/Toy_Story_2';
