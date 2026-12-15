ALTER TABLE users ADD COLUMN loan_status VARCHAR(16) NOT NULL DEFAULT 'UNDISCLOSED',
    ADD CONSTRAINT ck_users_loan_status CHECK (loan_status IN ('HESLB','NO_LOAN','OTHER_LOAN','UNDISCLOSED'));
ALTER TABLE posts ADD COLUMN target_loan_status VARCHAR(16) NULL,
    ADD CONSTRAINT ck_posts_loan_status CHECK (target_loan_status IS NULL OR target_loan_status IN ('HESLB','NO_LOAN','OTHER_LOAN'));

-- Rename only the accounts and notices created by the local seed scripts.
UPDATE posts p JOIN users u ON p.author_id = u.id
SET p.title = SUBSTRING(p.title, 8),
    p.body = CASE WHEN p.body LIKE 'Illustrative demo notice. %'
                  THEN SUBSTRING(p.body, 27) ELSE p.body END
WHERE p.title LIKE '[Demo] %' AND u.email IN
 ('demo.ict.staff@campusfeed.test','demo.unit.staff@campusfeed.test','demo.super.admin@campusfeed.test');

UPDATE users SET full_name = SUBSTRING(full_name, 6),
    registration_number = CASE WHEN registration_number LIKE 'DEMO-%'
        THEN CONCAT('CF-', SUBSTRING(registration_number, 6)) ELSE registration_number END,
    email = SUBSTRING(email, 6)
WHERE email IN ('demo.ict.l4.hostel@campusfeed.test','demo.ict.l4.outside@campusfeed.test',
 'demo.ict.l5.hostel@campusfeed.test','demo.business.l4.hostel@campusfeed.test',
 'demo.ict.degree@campusfeed.test','demo.electrical.veta@campusfeed.test',
 'demo.ict.staff@campusfeed.test','demo.unit.staff@campusfeed.test','demo.super.admin@campusfeed.test');

-- Assign illustrative funding states to the seeded local student accounts only.
UPDATE users SET loan_status = 'HESLB' WHERE email IN
 ('ict.l4.hostel@campusfeed.test','business.l4.hostel@campusfeed.test','ict.degree@campusfeed.test');
UPDATE users SET loan_status = 'NO_LOAN' WHERE email IN
 ('ict.l4.outside@campusfeed.test','electrical.veta@campusfeed.test');
UPDATE users SET loan_status = 'OTHER_LOAN' WHERE email = 'ict.l5.hostel@campusfeed.test';

UPDATE posts p JOIN users u ON p.author_id = u.id
SET p.body = REPLACE(REPLACE(REPLACE(p.body,
    'Demonstration notice for ', 'Notice for '),
    'This demonstration notice ', 'This notice '),
    'The demonstration canteen menu', 'The canteen menu')
WHERE u.email IN ('ict.staff@campusfeed.test','unit.staff@campusfeed.test','super.admin@campusfeed.test')
  AND p.title IN ('ICT Level 4 hostel briefing','College noticeboard introduction','Campus lunch menu');
