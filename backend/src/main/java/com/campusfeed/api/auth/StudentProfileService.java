package com.campusfeed.api.auth;

import com.campusfeed.api.domain.AccountRole;
import com.campusfeed.api.domain.Department;
import com.campusfeed.api.domain.StudyLevel;
import com.campusfeed.api.domain.UserAccount;
import com.campusfeed.api.repository.DepartmentRepository;
import com.campusfeed.api.repository.StudyLevelRepository;
import com.campusfeed.api.repository.UserAccountRepository;
import java.util.Locale;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.server.ResponseStatusException;

@Service
public class StudentProfileService {

    private final AuthService authService;
    private final UserAccountRepository userAccountRepository;
    private final DepartmentRepository departmentRepository;
    private final StudyLevelRepository studyLevelRepository;

    public StudentProfileService(
            AuthService authService,
            UserAccountRepository userAccountRepository,
            DepartmentRepository departmentRepository,
            StudyLevelRepository studyLevelRepository) {
        this.authService = authService;
        this.userAccountRepository = userAccountRepository;
        this.departmentRepository = departmentRepository;
        this.studyLevelRepository = studyLevelRepository;
    }

    @Transactional(readOnly = true)
    public StudentProfileResponse get(Long studentId) {
        return StudentProfileResponse.from(studentAccount(studentId));
    }

    @Transactional
    public StudentProfileResponse update(Long studentId, StudentProfileRequest request) {
        com.campusfeed.api.domain.AudienceChoices.validate(request.gender(), request.loanStatus(), true);
        UserAccount student = studentAccount(studentId);
        Department department = departmentRepository.findById(request.departmentId())
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.BAD_REQUEST, "Unknown department"));
        StudyLevel level = studyLevelRepository.findByCode(request.levelCode().trim().toUpperCase(Locale.ROOT))
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.BAD_REQUEST, "Unknown study level"));
        student.updateStudentProfile(
                request.fullName().trim(), department, level, request.gender(), request.residence(), request.loanStatus());
        return StudentProfileResponse.from(userAccountRepository.save(student));
    }

    private UserAccount studentAccount(Long studentId) {
        UserAccount account = authService.activeAccount(studentId);
        if (account.getRole() != AccountRole.STUDENT) {
            throw new ResponseStatusException(HttpStatus.FORBIDDEN, "A student account is required");
        }
        return account;
    }
}
