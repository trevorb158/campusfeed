package com.campusfeed.api.staff;

import com.campusfeed.api.auth.AuthService;
import com.campusfeed.api.auth.StudentProfileResponse;
import com.campusfeed.api.domain.AccountRole;
import com.campusfeed.api.domain.AudienceChoices;
import com.campusfeed.api.domain.UserAccount;
import com.campusfeed.api.repository.StudyLevelRepository;
import com.campusfeed.api.repository.UserAccountRepository;
import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.Locale;
import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Sort;
import org.springframework.http.HttpStatus;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.server.ResponseStatusException;

@Service
public class StudentManagementService {
    public record Students(List<StudentProfileResponse> items, int page, int totalPages) {}

    private final AuthService auth;
    private final UserAccountRepository users;
    private final StudyLevelRepository levels;
    private final PasswordEncoder passwords;

    public StudentManagementService(AuthService auth, UserAccountRepository users,
                                    StudyLevelRepository levels, PasswordEncoder passwords) {
        this.auth = auth;
        this.users = users;
        this.levels = levels;
        this.passwords = passwords;
    }

    private UserAccount hod(Long id) {
        UserAccount account = auth.activeAccount(id);
        if (account.getRole() != AccountRole.DEPT_ADMIN || account.getDepartment() == null) {
            throw new ResponseStatusException(HttpStatus.FORBIDDEN, "A department HOD account is required");
        }
        return account;
    }

    @Transactional(readOnly = true)
    public Students list(Long actorId, int page) {
        if (page < 0 || page > 100000) throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Invalid page");
        Long departmentId = hod(actorId).getDepartment().getId();
        var result = users.findByRoleAndDepartmentId(AccountRole.STUDENT, departmentId,
                PageRequest.of(page, 20, Sort.by("fullName", "id")));
        return new Students(result.getContent().stream().map(StudentProfileResponse::from).toList(),
                page, result.getTotalPages());
    }

    @Transactional
    public StudentProfileResponse save(Long actorId, Long studentId, StudentManagementRequest request) {
        var department = hod(actorId).getDepartment();
        AudienceChoices.validate(request.gender(), request.loanStatus(), true);
        var level = levels.findByCode(request.levelCode().trim().toUpperCase(Locale.ROOT))
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.BAD_REQUEST, "Unknown study level"));
        String email = request.email() == null || request.email().isBlank()
                ? null : request.email().trim().toLowerCase(Locale.ROOT);
        String number = request.registrationNumber().trim().toUpperCase(Locale.ROOT);
        UserAccount student = studentId == null ? null :
                users.findByIdAndRoleAndDepartmentId(studentId, AccountRole.STUDENT, department.getId())
                        .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Student not found"));
        if ((email != null && users.findByEmail(email).filter(user -> !user.getId().equals(studentId)).isPresent())
                || users.findByRegistrationNumberIgnoreCase(number).filter(user -> !user.getId().equals(studentId)).isPresent()
                || users.findByUsernameIgnoreCase(number).isPresent()) {
            throw new ResponseStatusException(HttpStatus.CONFLICT, "Email or admission number is already in use");
        }
        if (student == null) {
            String password = request.initialPassword();
            if (password == null || password.isBlank() || password.length() < 8 || password.getBytes(StandardCharsets.UTF_8).length > 72) {
                throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "An initial password of 8–72 bytes is required");
            }
            student = UserAccount.registerStudent(email, passwords.encode(password), request.fullName().trim(),
                    number, department, level, request.gender(), request.residence(), request.loanStatus());
        } else if (request.initialPassword() != null) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Profile edits cannot change passwords");
        }
        student.reviewStudentProfile(email, number, request.fullName().trim(), department, level,
                request.gender(), request.residence(), request.loanStatus());
        try {
            return StudentProfileResponse.from(users.saveAndFlush(student));
        } catch (DataIntegrityViolationException exception) {
            throw new ResponseStatusException(HttpStatus.CONFLICT, "Email or admission number is already in use");
        }
    }
}
