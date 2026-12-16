ALTER TABLE users ADD COLUMN can_reset_passwords BOOLEAN NOT NULL DEFAULT FALSE;
ALTER TABLE users ADD COLUMN credential_version BIGINT NOT NULL DEFAULT 0;
UPDATE users SET can_reset_passwords = TRUE
WHERE username = 'ICTUnit' AND email = 'ict.unit@campusfeed.test' AND role = 'UNIT_ADMIN';
CREATE TABLE password_reset_audit (
    id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    actor_id BIGINT NOT NULL,
    target_id BIGINT NOT NULL,
    reset_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_reset_actor FOREIGN KEY (actor_id) REFERENCES users(id),
    CONSTRAINT fk_reset_target FOREIGN KEY (target_id) REFERENCES users(id)
) ENGINE=InnoDB;
