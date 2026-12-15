-- Local demonstration accounts only. Run explicitly after Flyway migrations.
-- All listed accounts use the demonstration password: password.
-- Existing accounts are left unchanged on duplicate email or registration number.
INSERT INTO users
    (email, password_hash, full_name, registration_number, role, department_id, level_id, gender, residence, enabled)
SELECT seed.email, '{bcrypt}$2a$10$XZghG.hFOkKtVrwvKfjUwOAB8Q1J6AYGRt6Z38TJWfwvru2te3/pm', seed.full_name, seed.registration_number,
       seed.role, d.id, l.id, seed.gender, seed.residence, TRUE
FROM (
    SELECT 'demo.ict.l4.hostel@campusfeed.test' AS email, 'Demo ICT Level 4 Hostel' AS full_name, 'DEMO-ICT-L4-H' AS registration_number, 'STUDENT' AS role, 'ICT' AS department_code, 'L4' AS level_code, 'FEMALE' AS gender, 'HOSTEL' AS residence
    UNION ALL
    SELECT 'demo.ict.l4.outside@campusfeed.test', 'Demo ICT Level 4 Outside', 'DEMO-ICT-L4-N', 'STUDENT', 'ICT', 'L4', 'MALE', 'NON_HOSTEL'
    UNION ALL
    SELECT 'demo.ict.l5.hostel@campusfeed.test', 'Demo ICT Level 5 Hostel', 'DEMO-ICT-L5-H', 'STUDENT', 'ICT', 'L5', 'MALE', 'HOSTEL'
    UNION ALL
    SELECT 'demo.business.l4.hostel@campusfeed.test', 'Demo Business Level 4 Hostel', 'DEMO-BUS-L4-H', 'STUDENT', 'BUS', 'L4', 'FEMALE', 'HOSTEL'
    UNION ALL
    SELECT 'demo.ict.degree@campusfeed.test', 'Demo ICT Degree', 'DEMO-ICT-L71', 'STUDENT', 'ICT', 'L7-1', 'OTHER', 'NON_HOSTEL'
    UNION ALL
    SELECT 'demo.electrical.veta@campusfeed.test', 'Demo Electrical VETA', 'DEMO-EE-VETA', 'STUDENT', 'EE', 'VETA', 'MALE', 'HOSTEL'
    UNION ALL
    SELECT 'demo.ict.staff@campusfeed.test', 'Demo ICT Department Admin', NULL, 'DEPT_ADMIN', 'ICT', NULL, NULL, NULL
    UNION ALL
    SELECT 'demo.unit.staff@campusfeed.test', 'Demo Unit Admin', NULL, 'UNIT_ADMIN', NULL, NULL, NULL, NULL
    UNION ALL
    SELECT 'demo.super.admin@campusfeed.test', 'Demo Super Admin', NULL, 'SUPER_ADMIN', NULL, NULL, NULL, NULL
) AS seed
LEFT JOIN departments d ON d.code = seed.department_code
LEFT JOIN levels l ON l.code = seed.level_code
WHERE (seed.department_code IS NULL OR d.id IS NOT NULL)
  AND (seed.level_code IS NULL OR l.id IS NOT NULL)
ON DUPLICATE KEY UPDATE id = users.id;

SELECT email, role, enabled
FROM users
WHERE email IN (
    'demo.ict.l4.hostel@campusfeed.test',
    'demo.ict.l4.outside@campusfeed.test',
    'demo.ict.l5.hostel@campusfeed.test',
    'demo.business.l4.hostel@campusfeed.test',
    'demo.ict.degree@campusfeed.test',
    'demo.electrical.veta@campusfeed.test',
    'demo.ict.staff@campusfeed.test',
    'demo.unit.staff@campusfeed.test',
    'demo.super.admin@campusfeed.test'
)
ORDER BY role, email;
