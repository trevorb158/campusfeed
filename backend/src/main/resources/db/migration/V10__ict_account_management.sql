ALTER TABLE users ADD COLUMN can_manage_accounts BOOLEAN NOT NULL DEFAULT FALSE;
UPDATE users SET can_manage_accounts = TRUE
WHERE username = 'ICTUnit' AND email = 'ict.unit@campusfeed.test' AND role = 'UNIT_ADMIN';
