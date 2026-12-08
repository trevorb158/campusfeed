CREATE TABLE users (
    id BIGINT NOT NULL AUTO_INCREMENT,
    email VARCHAR(254) NOT NULL,
    password_hash VARCHAR(100) NOT NULL,
    full_name VARCHAR(120) NOT NULL,
    registration_number VARCHAR(40) NULL,
    role VARCHAR(20) NOT NULL,
    department_id BIGINT NULL,
    level_id BIGINT NULL,
    gender VARCHAR(12) NULL,
    residence VARCHAR(20) NULL,
    enabled BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    CONSTRAINT uk_users_email UNIQUE (email),
    CONSTRAINT uk_users_registration_number UNIQUE (registration_number),
    CONSTRAINT fk_users_department FOREIGN KEY (department_id) REFERENCES departments (id),
    CONSTRAINT fk_users_level FOREIGN KEY (level_id) REFERENCES levels (id),
    CONSTRAINT ck_users_role CHECK (role IN ('SUPER_ADMIN', 'DEPT_ADMIN', 'UNIT_ADMIN', 'STUDENT')),
    CONSTRAINT ck_users_gender CHECK (gender IS NULL OR gender IN ('FEMALE', 'MALE', 'OTHER')),
    CONSTRAINT ck_users_residence CHECK (residence IS NULL OR residence IN ('HOSTEL', 'NON_HOSTEL')),
    CONSTRAINT ck_student_profile_fields CHECK (
        role <> 'STUDENT' OR (
            registration_number IS NOT NULL AND department_id IS NOT NULL AND level_id IS NOT NULL
            AND gender IS NOT NULL AND residence IS NOT NULL
        )
    )
) ENGINE=InnoDB;

CREATE TABLE posts (
    id BIGINT NOT NULL AUTO_INCREMENT,
    author_id BIGINT NOT NULL,
    title VARCHAR(180) NOT NULL,
    body TEXT NOT NULL,
    type VARCHAR(12) NOT NULL,
    status VARCHAR(12) NOT NULL DEFAULT 'DRAFT',
    target_department_id BIGINT NULL,
    target_level_id BIGINT NULL,
    target_category VARCHAR(16) NULL,
    target_gender VARCHAR(12) NULL,
    target_residence VARCHAR(20) NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    published_at TIMESTAMP NULL,
    expires_at TIMESTAMP NULL,
    archived_at TIMESTAMP NULL,
    PRIMARY KEY (id),
    CONSTRAINT fk_posts_author FOREIGN KEY (author_id) REFERENCES users (id),
    CONSTRAINT fk_posts_department FOREIGN KEY (target_department_id) REFERENCES departments (id),
    CONSTRAINT fk_posts_level FOREIGN KEY (target_level_id) REFERENCES levels (id),
    CONSTRAINT ck_posts_type CHECK (type IN ('NEWS', 'ADVERT')),
    CONSTRAINT ck_posts_status CHECK (status IN ('DRAFT', 'PUBLISHED', 'ARCHIVED')),
    CONSTRAINT ck_posts_gender CHECK (target_gender IS NULL OR target_gender IN ('FEMALE', 'MALE', 'OTHER')),
    CONSTRAINT ck_posts_residence CHECK (target_residence IS NULL OR target_residence IN ('HOSTEL', 'NON_HOSTEL')),
    CONSTRAINT ck_posts_level_or_category CHECK (target_level_id IS NULL OR target_category IS NULL),
    CONSTRAINT ck_posts_category CHECK (target_category IS NULL OR target_category IN ('VETA', 'DIPLOMA', 'DEGREE')),
    INDEX idx_posts_feed (status, published_at, expires_at)
) ENGINE=InnoDB;
