package com.campusfeed.api.staff;

import com.campusfeed.api.auth.AuthService;
import com.campusfeed.api.domain.*;
import com.campusfeed.api.repository.*;
import java.nio.charset.StandardCharsets;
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
public class AccountManagementService {
    public record Account(Long id, String fullName, String email, AccountRole role, String username,
                          String registrationNumber, String officeName, Long departmentId, String levelCode,
                          Gender gender, ResidenceStatus residence, LoanStatus loanStatus,
                          boolean enabled, boolean protectedAccount) {
        static Account from(UserAccount u) {
            return new Account(u.getId(), u.getFullName(), u.getEmail(), u.getRole(), u.getUsername(),
                    u.getRegistrationNumber(), u.getOfficeName(), u.getDepartment() == null ? null : u.getDepartment().getId(),
                    u.getLevel() == null ? null : u.getLevel().getCode(), u.getGender(), u.getResidence(), u.getLoanStatus(),
                    u.isEnabled(), u.canManageAccounts() || u.canResetPasswords());
        }
    }
    public record Accounts(java.util.List<Account> items, int page, int totalPages) {}

    private final AuthService auth;
    private final UserAccountRepository users;
    private final DepartmentRepository departments;
    private final StudyLevelRepository levels;
    private final PasswordEncoder passwords;

    public AccountManagementService(AuthService auth, UserAccountRepository users, DepartmentRepository departments,
                                    StudyLevelRepository levels, PasswordEncoder passwords) {
        this.auth = auth; this.users = users; this.departments = departments; this.levels = levels; this.passwords = passwords;
    }

    private void authorize(Long actorId) {
        var actor = auth.activeAccount(actorId);
        if (actor.getRole() != AccountRole.UNIT_ADMIN || !actor.canManageAccounts()) {
            throw new ResponseStatusException(HttpStatus.FORBIDDEN, "ICT Unit account-management permission required");
        }
    }

    @Transactional(readOnly = true)
    public Accounts list(Long actorId, String query, int page) {
        authorize(actorId);
        String term = query == null ? "" : query.trim();
        if (page < 0 || page > 100000 || term.length() > 100) bad("Invalid search or page");
        var result = users.searchManagedAccounts(term, PageRequest.of(page, 20, Sort.by("fullName", "id")));
        return new Accounts(result.getContent().stream().map(Account::from).toList(), page, result.getTotalPages());
    }

    @Transactional
    public Account save(Long actorId, Long id, ManagedAccountRequest r) {
        authorize(actorId);
        UserAccount account = id == null ? null : users.lockForPasswordReset(id)
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Account not found"));
        if (account != null && (actorId.equals(id) || account.canManageAccounts() || account.canResetPasswords())) {
            throw new ResponseStatusException(HttpStatus.FORBIDDEN, "ICT recovery accounts require administrator assistance");
        }
        if (account != null && account.getRole() != r.role()) bad("Account role cannot be changed");
        if (account != null && r.initialPassword() != null) bad("Use Password resets to change a password");
        String email = clean(r.email());
        if (email != null) email = email.toLowerCase(Locale.ROOT);
        String name = r.fullName().trim();
        var department = r.departmentId() == null ? null : departments.findById(r.departmentId())
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.BAD_REQUEST, "Unknown department"));
        String username = clean(r.username());
        String number = clean(r.registrationNumber());
        if (r.role() == AccountRole.STUDENT) {
            if (department == null || number == null || !number.matches("[A-Za-z0-9][A-Za-z0-9./_-]{0,39}"))
                bad("Select a department and enter a valid admission number");
            number = number.toUpperCase(Locale.ROOT);
            username = null;
            AudienceChoices.validate(r.gender(), r.loanStatus(), true);
            if (r.residence() == null || clean(r.levelCode()) == null) bad("Study level and residence are required");
        } else {
            if (username == null || !username.matches("[A-Za-z][A-Za-z0-9._-]{1,79}")) bad("Enter a valid staff username");
            if (r.role() == AccountRole.DEPT_ADMIN && department == null) bad("A department HOD needs a department");
            number = null;
        }
        String finalEmail = email, finalUsername = username, finalNumber = number;
        if ((email != null && users.findByEmail(email).filter(u -> !u.getId().equals(id)).isPresent())
                || (username != null && (users.findByUsernameIgnoreCase(username).filter(u -> !u.getId().equals(id)).isPresent()
                    || users.findByRegistrationNumberIgnoreCase(username).isPresent()))
                || (number != null && (users.findByRegistrationNumberIgnoreCase(number).filter(u -> !u.getId().equals(id)).isPresent()
                    || users.findByUsernameIgnoreCase(number).isPresent()))) bad("Email or sign-in identifier is already in use");
        StudyLevel level = r.role() == AccountRole.STUDENT ? levels.findByCode(r.levelCode().trim().toUpperCase(Locale.ROOT))
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.BAD_REQUEST, "Unknown study level")) : null;
        if (account == null) {
            String password = r.initialPassword();
            if (password == null || password.isBlank() || password.length() < 8 || password.getBytes(StandardCharsets.UTF_8).length > 72)
                bad("An initial password of 8–72 bytes is required");
            String hash = passwords.encode(password);
            account = r.role() == AccountRole.STUDENT
                    ? UserAccount.registerStudent(email, hash, name, number, department, level, r.gender(), r.residence(), r.loanStatus())
                    : UserAccount.registerStaff(email, username, hash, name, clean(r.officeName()), r.role(), department);
        } else {
            account.invalidateSessions();
        }
        if (r.role() == AccountRole.STUDENT) {
            account.reviewStudentProfile(email, number, name, department, level, r.gender(), r.residence(), r.loanStatus());
            account.setAccountEnabled(r.enabled());
        } else account.updateStaff(email, username, name, clean(r.officeName()), department, r.enabled());
        try { return Account.from(users.saveAndFlush(account)); }
        catch (DataIntegrityViolationException ex) { throw new ResponseStatusException(HttpStatus.CONFLICT, "Sign-in identifier or email already exists"); }
    }

    private static String clean(String value) { return value == null || value.isBlank() ? null : value.trim(); }
    private static void bad(String message) { throw new ResponseStatusException(HttpStatus.BAD_REQUEST, message); }
}
