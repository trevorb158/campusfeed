CREATE TABLE roles (
    id BIGINT NOT NULL AUTO_INCREMENT,
    name VARCHAR(30) NOT NULL,
    PRIMARY KEY (id),
    CONSTRAINT uk_roles_name UNIQUE (name)
) ENGINE=InnoDB;

CREATE TABLE departments (
    id BIGINT NOT NULL AUTO_INCREMENT,
    code VARCHAR(10) NOT NULL,
    name VARCHAR(100) NOT NULL,
    PRIMARY KEY (id),
    CONSTRAINT uk_departments_code UNIQUE (code)
) ENGINE=InnoDB;

CREATE TABLE levels (
    id BIGINT NOT NULL AUTO_INCREMENT,
    code VARCHAR(10) NOT NULL,
    display_name VARCHAR(50) NOT NULL,
    category VARCHAR(16) NOT NULL,
    sort_order SMALLINT NOT NULL,
    PRIMARY KEY (id),
    CONSTRAINT uk_levels_code UNIQUE (code),
    CONSTRAINT ck_levels_category CHECK (category IN ('VETA', 'DIPLOMA', 'DEGREE'))
) ENGINE=InnoDB;

INSERT INTO roles (name) VALUES
    ('SUPER_ADMIN'),
    ('DEPT_ADMIN'),
    ('UNIT_ADMIN'),
    ('STUDENT');

INSERT INTO departments (code, name) VALUES
    ('ICT', 'Information and Communication Technology'),
    ('EE', 'Electrical Engineering'),
    ('BUS', 'Business and Accounting'),
    ('MECH', 'Mechanical Engineering'),
    ('CIVIL', 'Civil and Building Engineering');

INSERT INTO levels (code, display_name, category, sort_order) VALUES
    ('VETA', 'VETA', 'VETA', 1),
    ('L4', 'Level 4', 'DIPLOMA', 2),
    ('L5', 'Level 5', 'DIPLOMA', 3),
    ('L6', 'Level 6', 'DIPLOMA', 4),
    ('L7-1', 'Level 7-1', 'DEGREE', 5),
    ('L7-2', 'Level 7-2', 'DEGREE', 6),
    ('L8', 'Level 8', 'DEGREE', 7);
