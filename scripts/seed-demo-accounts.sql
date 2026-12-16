-- Local demonstration accounts only. Run explicitly after Flyway migrations.
-- All listed accounts use the demonstration password: password.
-- Existing accounts are left unchanged on duplicate email or registration number.
INSERT INTO users
    (email, password_hash, full_name, registration_number, role, department_id, level_id, gender, residence, enabled)
SELECT seed.email, '{bcrypt}$2a$10$XZghG.hFOkKtVrwvKfjUwOAB8Q1J6AYGRt6Z38TJWfwvru2te3/pm', seed.full_name, seed.registration_number,
       seed.role, d.id, l.id, seed.gender, seed.residence, TRUE
FROM (
    SELECT 'ict.l4.hostel@campusfeed.test' AS email, 'ICT Level 4 Hostel' AS full_name, 'CF-ICT-L4-H' AS registration_number, 'STUDENT' AS role, 'ICT' AS department_code, 'L4' AS level_code, 'FEMALE' AS gender, 'HOSTEL' AS residence
    UNION ALL
    SELECT 'ict.l4.outside@campusfeed.test', 'ICT Level 4 Outside', 'CF-ICT-L4-N', 'STUDENT', 'ICT', 'L4', 'MALE', 'NON_HOSTEL'
    UNION ALL
    SELECT 'ict.l5.hostel@campusfeed.test', 'ICT Level 5 Hostel', 'CF-ICT-L5-H', 'STUDENT', 'ICT', 'L5', 'MALE', 'HOSTEL'
    UNION ALL
    SELECT 'business.l4.hostel@campusfeed.test', 'Business Level 4 Hostel', 'CF-BUS-L4-H', 'STUDENT', 'BUS', 'L4', 'FEMALE', 'HOSTEL'
    UNION ALL
    SELECT 'ict.degree@campusfeed.test', 'ICT Degree', 'CF-ICT-L71', 'STUDENT', 'ICT', 'L7-1', 'OTHER', 'NON_HOSTEL'
    UNION ALL
    SELECT 'electrical.veta@campusfeed.test', 'Electrical VETA', 'CF-EE-VETA', 'STUDENT', 'EE', 'VETA', 'MALE', 'HOSTEL'
    UNION ALL
    SELECT 'ict.staff@campusfeed.test', 'ICT Department Admin', NULL, 'DEPT_ADMIN', 'ICT', NULL, NULL, NULL
    UNION ALL
    SELECT 'unit.staff@campusfeed.test', 'Unit Admin', NULL, 'UNIT_ADMIN', NULL, NULL, NULL, NULL
    UNION ALL
    SELECT 'super.admin@campusfeed.test', 'Super Admin', NULL, 'SUPER_ADMIN', NULL, NULL, NULL, NULL
) AS seed
LEFT JOIN departments d ON d.code = seed.department_code
LEFT JOIN levels l ON l.code = seed.level_code
WHERE (seed.department_code IS NULL OR d.id IS NOT NULL)
  AND (seed.level_code IS NULL OR l.id IS NOT NULL)
ON DUPLICATE KEY UPDATE id = users.id;

SELECT email, role, enabled
FROM users
WHERE email IN (
    'ict.l4.hostel@campusfeed.test',
    'ict.l4.outside@campusfeed.test',
    'ict.l5.hostel@campusfeed.test',
    'business.l4.hostel@campusfeed.test',
    'ict.degree@campusfeed.test',
    'electrical.veta@campusfeed.test',
    'ict.staff@campusfeed.test',
    'unit.staff@campusfeed.test',
    'super.admin@campusfeed.test'
)
ORDER BY role, email;

UPDATE users SET loan_status = 'HESLB' WHERE email IN
 ('ict.l4.hostel@campusfeed.test','business.l4.hostel@campusfeed.test','ict.degree@campusfeed.test') AND loan_status = 'UNDISCLOSED';
UPDATE users SET loan_status = 'PRIVATE' WHERE email IN
 ('ict.l4.outside@campusfeed.test','electrical.veta@campusfeed.test') AND loan_status = 'UNDISCLOSED';
UPDATE users SET loan_status = 'GOVERNMENT_SPONSORED' WHERE email = 'ict.l5.hostel@campusfeed.test' AND loan_status = 'UNDISCLOSED';

-- Issuing office labels for these local demonstration accounts.
UPDATE users SET office_name = 'Registrar' WHERE email = 'super.admin@campusfeed.test' AND office_name IS NULL;
UPDATE users SET office_name = 'College services' WHERE email = 'unit.staff@campusfeed.test' AND office_name IS NULL;
UPDATE users SET username = 'ICTHOD' WHERE email = 'ict.staff@campusfeed.test' AND username IS NULL;
UPDATE users SET username = 'Dean' WHERE email = 'unit.staff@campusfeed.test' AND username IS NULL;
UPDATE users SET username = 'registrar' WHERE email = 'super.admin@campusfeed.test' AND username IS NULL;

-- Department HODs and college offices. These local accounts share the demo password above.
INSERT INTO users (email, username, password_hash, full_name, office_name, role, department_id, enabled)
SELECT seed.email, seed.username, '{bcrypt}$2a$10$XZghG.hFOkKtVrwvKfjUwOAB8Q1J6AYGRt6Z38TJWfwvru2te3/pm',
       seed.full_name, seed.office_name, seed.role, d.id, TRUE
FROM (
    SELECT 'ee.hod@campusfeed.test' AS email, 'EEHOD' AS username, 'Electrical Engineering HOD' AS full_name,
           'Electrical Engineering Department' AS office_name, 'DEPT_ADMIN' AS role, 'EE' AS department_code
    UNION ALL SELECT 'business.hod@campusfeed.test', 'BUSHOD', 'Business and Accounting HOD', 'Business and Accounting Department', 'DEPT_ADMIN', 'BUS'
    UNION ALL SELECT 'mech.hod@campusfeed.test', 'MECHHOD', 'Mechanical Engineering HOD', 'Mechanical Engineering Department', 'DEPT_ADMIN', 'MECH'
    UNION ALL SELECT 'civil.hod@campusfeed.test', 'CIVILHOD', 'Civil and Building Engineering HOD', 'Civil and Building Engineering Department', 'DEPT_ADMIN', 'CIVIL'
    UNION ALL SELECT 'loan.officer@campusfeed.test', 'LoanOfficer', 'Loan Officer', 'Loan Office', 'UNIT_ADMIN', NULL
    UNION ALL SELECT 'admission@campusfeed.test', 'Admission', 'Admission Office', 'Admission Office', 'UNIT_ADMIN', NULL
    UNION ALL SELECT 'ict.unit@campusfeed.test', 'ICTUnit', 'ICT Unit', 'ICT Unit', 'UNIT_ADMIN', NULL
) AS seed
LEFT JOIN departments d ON d.code = seed.department_code
WHERE seed.department_code IS NULL OR d.id IS NOT NULL
ON DUPLICATE KEY UPDATE id = users.id;

SELECT username, full_name, role, department_id, enabled FROM users
WHERE username IN ('ICTHOD', 'EEHOD', 'BUSHOD', 'MECHHOD', 'CIVILHOD',
                   'LoanOfficer', 'Admission', 'ICTUnit', 'Dean', 'registrar')
ORDER BY role, username;

UPDATE users SET can_reset_passwords = TRUE, can_manage_accounts = TRUE
WHERE username = 'ICTUnit' AND email = 'ict.unit@campusfeed.test' AND role = 'UNIT_ADMIN';
