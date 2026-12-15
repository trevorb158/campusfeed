-- Preserve historical values until a student or staff member updates them.
ALTER TABLE users MODIFY COLUMN loan_status VARCHAR(24) NOT NULL DEFAULT 'UNDISCLOSED',
    DROP CHECK ck_users_loan_status,
    ADD CONSTRAINT ck_users_loan_status CHECK
    (loan_status IN ('HESLB','PRIVATE','GOVERNMENT_SPONSORED','NO_LOAN','OTHER_LOAN','UNDISCLOSED'));
ALTER TABLE posts MODIFY COLUMN target_loan_status VARCHAR(24) NULL,
    DROP CHECK ck_posts_loan_status,
    ADD CONSTRAINT ck_posts_loan_status CHECK
    (target_loan_status IS NULL OR target_loan_status IN
     ('HESLB','PRIVATE','GOVERNMENT_SPONSORED','NO_LOAN','OTHER_LOAN'));
