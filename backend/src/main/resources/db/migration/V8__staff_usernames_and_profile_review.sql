ALTER TABLE users ADD COLUMN username VARCHAR(80) NULL;
ALTER TABLE users ADD CONSTRAINT uk_users_username UNIQUE (username);
ALTER TABLE users ADD COLUMN profile_reviewed BOOLEAN NOT NULL DEFAULT FALSE;
ALTER TABLE users MODIFY COLUMN email VARCHAR(254) NULL;

UPDATE users SET username = 'ICTHOD' WHERE email = 'ict.staff@campusfeed.test' AND role = 'DEPT_ADMIN';
UPDATE users SET username = 'Dean' WHERE email = 'unit.staff@campusfeed.test' AND role = 'UNIT_ADMIN';
UPDATE users SET username = 'registrar' WHERE email = 'super.admin@campusfeed.test' AND role = 'SUPER_ADMIN';
UPDATE users SET username = CONCAT('staff', id) WHERE role <> 'STUDENT' AND username IS NULL;
